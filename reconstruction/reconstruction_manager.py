"""
Coordinates the reconstruction of the master key from controller shares.
"""

from typing import List, Mapping
import config

from reconstruction.share_collector import ShareCollector
from reconstruction.threshold_validator import ThresholdValidator
from crypto.lagrange import reconstruct_secret
from crypto.key_encoding import int_to_bytes
from storage.audit_repository import AuditRepository
from storage.key_repository import KeyRepository

class ReconstructionManager:
    def __init__(self):
        self.collector = ShareCollector()
        self.audit_repo = AuditRepository()
        self.key_repo = KeyRepository()

    def reconstruct_master_key(
        self,
        controllers: List,
        tokens: Mapping[int, str]
    ) -> bytes:
        """
        Collects shares, validates the threshold, reconstructs the key,
        and returns it as bytes.
        """
        key_bytes, _ = self.reconstruct_master_key_with_count(controllers, tokens)
        return key_bytes

    def reconstruct_master_key_with_count(
        self,
        controllers: List,
        tokens: Mapping[int, str]
    ) -> tuple[bytes, int]:
        """
        Collects shares, validates the threshold, reconstructs the key,
        and returns (key_bytes, shares_used).
        """
        # 1. Get the active key version from the database
        active_key = self.key_repo.get_active_key()
        if not active_key:
            raise RuntimeError("No active key version found in the database")

        # 2. Collect and validate shares (authenticity, integrity, structure)
        shares = self.collector.collect_shares(
            controllers=controllers,
            tokens=tokens,
            key_version=active_key.version
        )

        # 3. Validate we have enough valid, distinct shares
        if not ThresholdValidator.has_enough_shares(shares):
            self.audit_repo.log_event(
                event_type="THRESHOLD_NOT_MET",
                actor="RECONSTRUCTION_MANAGER",
                details={
                    "key_version": active_key.version,
                    "collected": len(shares),
                    "required": config.THRESHOLD
                }
            )
            raise RuntimeError(
                f"Threshold not met. Need {config.THRESHOLD} shares, "
                f"but only have {len(shares)} valid shares."
            )

        # 4. Reconstruct the secret integer using Lagrange Interpolation
        secret_int = reconstruct_secret(shares, config.PRIME_P)

        # 5. Log the success event
        self.audit_repo.log_event(
            event_type="THRESHOLD_MET",
            actor="RECONSTRUCTION_MANAGER",
            details={
                "key_version": active_key.version,
                "shares_used": len(shares)
            }
        )

        # 6. Convert back to raw bytes (32 bytes for a 256-bit key)
        return int_to_bytes(secret_int, length=32), len(shares)