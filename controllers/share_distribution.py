"""
Handles the distribution of Shamir shares to the controllers.
"""

import hashlib
from typing import List, Tuple
from controllers.substation import SubstationController
from storage.share_repository import ShareRepository

class ShareDistribution:
    def __init__(self):
        self.share_repo = ShareRepository()

    def _compute_share_hash(self, share: Tuple[int, int]) -> str:
        """Computes the canonical SHA-256 hash of a share."""
        share_str = f"{share[0]}:{share[1]}"
        return hashlib.sha256(share_str.encode('utf-8')).hexdigest()

    def distribute_shares(
        self, 
        controllers: List[SubstationController], 
        shares: List[Tuple[int, int]], 
        key_version: int
    ):
        """
        Assigns shares to controllers in memory and records the assignment 
        and integrity hash in the database.
        """
        if len(controllers) != len(shares):
            raise ValueError("Number of controllers and shares must match")

        for i, controller in enumerate(controllers):
            share = shares[i]
            
            # 1. Assign in memory
            controller.assign_share(share)
            
            # 2. Compute hash and save assignment to DB
            share_hash = self._compute_share_hash(share)
            self.share_repo.record_assignment(
                key_version=key_version,
                controller_id=controller.controller_id,
                integrity_hash=share_hash
            )