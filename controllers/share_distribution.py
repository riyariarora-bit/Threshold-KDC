"""
Handles the distribution of Shamir shares to the controllers.
"""

from typing import List, Tuple
from controllers.substation import SubstationController
from storage.share_repository import ShareRepository
from security.share_integrity import ShareIntegrity


class ShareDistribution:
    def __init__(self):
        self.share_repo = ShareRepository()
        self.integrity = ShareIntegrity()

    def _compute_share_hash(
        self,
        share: Tuple[int, int],
        key_version: int,
        controller_id: int
    ) -> str:
        """Delegates to ShareIntegrity so the hash formula never diverges."""
        return self.integrity.compute_hash(share, key_version, controller_id)

    def distribute_shares(
        self,
        controllers: List[SubstationController],
        shares: List[Tuple[int, int]],
        key_version: int
    ):
        """Assigns shares in memory and records their hashes in the database."""
        if len(controllers) != len(shares):
            raise ValueError("Number of controllers and shares must match")

        for i, controller in enumerate(controllers):
            share = shares[i]
            controller.assign_share(share)

            share_hash = self._compute_share_hash(
                share,
                key_version,
                controller.controller_id
            )
            self.share_repo.record_assignment(
                key_version=key_version,
                controller_id=controller.controller_id,
                integrity_hash=share_hash
            )