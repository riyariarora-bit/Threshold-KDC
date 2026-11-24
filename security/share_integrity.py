"""
Verifies the integrity of a share against the trusted hash in the database.
"""

import hashlib
import hmac
from typing import Tuple

from storage.share_repository import ShareRepository
from security.input_validation import InputValidator


class ShareIntegrity:

    def __init__(self):
        self.share_repo = ShareRepository()

    @staticmethod
    def compute_hash(
        share: Tuple[int, int],
        key_version: int,
        controller_id: int
    ) -> str:
        """Computes a SHA-256 hash bound to a specific share assignment."""
        InputValidator.validate_share(share)
        InputValidator.validate_controller_id(controller_id)

        if type(key_version) is not int or key_version < 1:
            raise ValueError("Key version must be a positive integer")

        x, y = share
        canonical_data = f"{key_version}:{controller_id}:{x}:{y}"
        return hashlib.sha256(canonical_data.encode("utf-8")).hexdigest()

    def verify_share(
        self,
        key_version: int,
        controller_id: int,
        share: Tuple[int, int]
    ) -> bool:
        """Verifies a share against its trusted database hash."""
        InputValidator.validate_controller_id(controller_id)
        InputValidator.validate_share(share)

        if type(key_version) is not int or key_version < 1:
            raise ValueError("Key version must be a positive integer")

        if share[0] != controller_id:
            return False

        current_hash = self.compute_hash(share, key_version, controller_id)
        assignments = self.share_repo.get_assignments_for_controller(controller_id)

        for assignment in assignments:
            if isinstance(assignment, dict):
                assignment_version = assignment.get("key_version")
                trusted_hash = assignment.get("integrity_hash")
            else:
                assignment_version = getattr(assignment, "key_version", None)
                trusted_hash = getattr(assignment, "integrity_hash", None)

            if assignment_version == key_version:
                if not isinstance(trusted_hash, str):
                    return False
                if len(trusted_hash) != 64:
                    return False
                return hmac.compare_digest(current_hash, trusted_hash)

        return False