# """
# The KDC Manager orchestrates the initialization and lifecycle
# of the master key, the controllers, and the database persistence.
# """

# from typing import List
# import config

# from crypto.shamir import split_secret
# from kdc.key_generator import generate_master_key, MasterKey
# from controllers.substation import SubstationController
# from controllers.controller_manager import ControllerManager
# from controllers.share_distribution import ShareDistribution

# # Import repositories
# from storage.key_repository import KeyRepository
# from storage.audit_repository import AuditRepository

# class KDCManager:

#     def __init__(self):
#         # Master key remains in memory and is never stored in the DB.
#         self.master_key: MasterKey | None = None
        
#         # Initialize managers and repositories
#         self.controller_manager = ControllerManager()
#         self.share_distributor = ShareDistribution()
#         self.key_repo = KeyRepository()
#         self.audit_repo = AuditRepository()
        
#         self.controllers: List[SubstationController] = []

#     def initialize_system(self) -> List[SubstationController]:
#         """
#         Generates the master key, splits it, initializes
#         the controllers, and persists everything to Supabase.
#         """

#         if self.master_key is not None:
#             raise RuntimeError("KDC system is already initialized")

#         # 1. Generate the 256-bit master key.
#         master_key = generate_master_key()

#         # 2. Split the key using Shamir's Secret Sharing.
#         shares = split_secret(
#             secret=master_key.as_int,
#             n=config.NUM_CONTROLLERS,
#             t=config.THRESHOLD,
#             p=config.PRIME_P
#         )

#         if len(shares) != config.NUM_CONTROLLERS:
#             raise RuntimeError("Incorrect number of shares generated")

#         # 3. Initialize controllers (saves to DB if they don't exist)
#         controllers = self.controller_manager.initialize_controllers()

#         # 4. Persist to Database
#         try:
#             # A. Save the Key Metadata
#             key_meta = self.key_repo.create_key_version(
#                 version=1, 
#                 threshold=config.THRESHOLD, 
#                 total_shares=config.NUM_CONTROLLERS, 
#                 status="ACTIVE"
#             )

#             # B. Distribute shares (assigns in memory + records hashes in DB)
#             self.share_distributor.distribute_shares(
#                 controllers=controllers,
#                 shares=shares,
#                 key_version=key_meta.version
#             )

#             # C. Log the success event
#             self.audit_repo.log_event(
#                 event_type="SYSTEM_INIT",
#                 actor="KDC_MANAGER",
#                 details={
#                     "key_version": key_meta.version, 
#                     "threshold": key_meta.threshold,
#                     "total_shares": key_meta.total_shares
#                 }
#             )
#         except Exception as e:
#             # Log failure and re-raise
#             self.audit_repo.log_event(
#                 event_type="SYSTEM_INIT_FAILED",
#                 actor="KDC_MANAGER",
#                 details={"error": str(e)}
#             )
#             raise e

#         # 5. Commit initialized state only after successful setup.
#         self.master_key = master_key
#         self.controllers = controllers

#         return self.controllers

"""
The KDC Manager orchestrates the initialization and lifecycle
of the master key, the controllers, and the database persistence.
"""

from typing import List
import config

from crypto.shamir import split_secret
from kdc.key_generator import generate_master_key, MasterKey
from controllers.substation import SubstationController
from controllers.controller_manager import ControllerManager
from controllers.share_distribution import ShareDistribution

from storage.key_repository import KeyRepository
from storage.audit_repository import AuditRepository


class KDCManager:

    def __init__(self):
        # Master key remains in memory and is never stored in the DB.
        self.master_key: MasterKey | None = None

        self.controller_manager = ControllerManager()
        self.share_distributor = ShareDistribution()
        self.key_repo = KeyRepository()
        self.audit_repo = AuditRepository()

        self.controllers: List[SubstationController] = []

    def initialize_system(self) -> List[SubstationController]:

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

        # 3. Initialize controllers.
        controllers = self.controller_manager.initialize_controllers()

        try:
            # 4. Find the next available key version.
            existing_keys = self.key_repo.get_all()

            next_version = max(
                (key.version for key in existing_keys),
                default=0
            ) + 1

            # 5. Check for an existing active key.
            active_key = self.key_repo.get_active_key()

            if active_key is not None:
                self.key_repo.revoke_key_version(active_key.version)

                self.audit_repo.log_event(
                    event_type="KEY_REVOKED",
                    actor="KDC_MANAGER",
                    details={
                        "key_version": active_key.version,
                        "reason": "New system initialization"
                    }
                )

            # 6. Create the new active key version.
            key_meta = self.key_repo.create_key_version(
                version=next_version,
                threshold=config.THRESHOLD,
                total_shares=config.NUM_CONTROLLERS,
                status="ACTIVE"
            )

            # 7. Distribute shares.
            self.share_distributor.distribute_shares(
                controllers=controllers,
                shares=shares,
                key_version=key_meta.version
            )

            # 8. Log successful initialization.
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
            self.audit_repo.log_event(
                event_type="SYSTEM_INIT_FAILED",
                actor="KDC_MANAGER",
                details={"error": str(e)}
            )
            raise

        # 9. Commit initialized state in memory.
        self.master_key = master_key
        self.controllers = controllers

        return self.controllers
