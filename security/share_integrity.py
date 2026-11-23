"""
Verifies the integrity of a share against the trusted hash in the database.
"""

import hashlib
from typing import Tuple
from storage.share_repository import ShareRepository

class ShareIntegrity:
    def __init__(self):
        self.share_repo = ShareRepository()

    @staticmethod
    def compute_hash(share: Tuple[int, int]) -> str:
        """Computes the canonical SHA-256 hash of a share."""
        share_str = f"{share[0]}:{share[1]}"
        return hashlib.sha256(share_str.encode('utf-8')).hexdigest()

    def verify_share(self, key_version: int, controller_id: int, share: Tuple[int, int]) -> bool:
        """
        Checks if the given share matches the integrity hash stored in the database.
        """
        # 1. Compute the current hash of the share in memory
        current_hash = self.compute_hash(share)

        # 2. Fetch the trusted hash from the database
        assignments = self.share_repo.get_assignments_for_controller(controller_id)
        
        # Find the assignment for the specific key version
        trusted_hash = None
        for assignment in assignments:
            if assignment.key_version == key_version:
                trusted_hash = assignment.integrity_hash
                break

        if trusted_hash is None:
            raise ValueError(f"No share assignment found for Controller {controller_id} on Key {key_version}")

        # 3. Compare them
        return current_hash == trusted_hash