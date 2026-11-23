"""
The KDC Manager orchestrates the initialization and lifecycle
of the master key, the controllers, and the database persistence.
"""

import hashlib
from typing import List
import config

from crypto.shamir import split_secret
from kdc.key_generator import generate_master_key, MasterKey
from controllers.substation import SubstationController

# Import our new repositories
from storage.controller_repository import ControllerRepository
from storage.key_repository import KeyRepository
from storage.share_repository import ShareRepository
from storage.audit_repository import AuditRepository


class KDCManager:

    def __init__(self):
        # Master key remains in memory and is never stored in the DB.
        self.master_key: MasterKey | None = None
        self.controllers: List[SubstationController] = []
        
        # Initialize repositories
        self.controller_repo = ControllerRepository()
        self.key_repo = KeyRepository()
        self.share_repo = ShareRepository()
        self.audit_repo = AuditRepository()

    def _compute_share_hash(self, share: tuple[int, int]) -> str:
        """
        Computes a canonical SHA-256 hash of the share coordinates (x, y).
        We hash the string representation to ensure consistency.
        """
        share_str = f"{share[0]}:{share[1]}"
        return hashlib.sha256(share_str.encode('utf-8')).hexdigest()

    def initialize_system(self) -> List[SubstationController]:
        """
        Generates the master key, splits it, initializes
        the controllers, and persists everything to Supabase.
        """

        if self.master_key is not None:
            raise RuntimeError("KDC system is already initialized")

        # 1. Generate the 256-bit master key.
        master_key = generate_master_key()

        # 2. Split the key using Shamir's Secret Sharing.
        shares = split_secret(
            secret=master_key.as_int,
            n=config.NUM_CONTROLLERS,
            t=config.THRESHOLD,
            p=config.PRIME_P
        )

        if len(shares) != config.NUM_CONTROLLERS:
            raise RuntimeError("Incorrect number of shares generated")

        # 3. Create local controller objects
        controllers = []
        for i, share in enumerate(shares):
            controller = SubstationController(
                controller_id=i + 1,
                name=f"Substation-{chr(65 + i)}"
            )
            controller.assign_share(share)
            controllers.append(controller)

        # 4. Persist to Database (Atomic-ish flow)
        try:
            # A. Save the Key Metadata
            key_meta = self.key_repo.create_key_version(
                version=1, 
                threshold=config.THRESHOLD, 
                total_shares=config.NUM_CONTROLLERS, 
                status="ACTIVE"
            )

            # B. Save Controllers and Share Assignments
            for c in controllers:
                # Save controller record
                self.controller_repo.create_controller(
                    controller_id=c.controller_id, 
                    name=c.name, 
                    status="ONLINE"
                )
                
                # Compute and save share assignment hash
                share_hash = self._compute_share_hash(c.share)
                self.share_repo.record_assignment(
                    key_version=key_meta.version,
                    controller_id=c.controller_id,
                    integrity_hash=share_hash
                )

            # C. Log the success event
            self.audit_repo.log_event(
                event_type="SYSTEM_INIT",
                actor="KDC_MANAGER",
                details={
                    "key_version": key_meta.version, 
                    "threshold": key_meta.threshold,
                    "total_shares": key_meta.total_shares
                }
            )
        except Exception as e:
            # If any database operation fails, we should ideally rollback.
            # For now, we log the failure and re-raise.
            self.audit_repo.log_event(
                event_type="SYSTEM_INIT_FAILED",
                actor="KDC_MANAGER",
                details={"error": str(e)}
            )
            raise e

        # 5. Commit initialized state only after successful setup.
        self.master_key = master_key
        self.controllers = controllers

        return self.controllers