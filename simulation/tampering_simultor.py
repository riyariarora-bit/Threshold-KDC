"""
Simulates share tampering and demonstrates that the integrity
checker rejects the tampered share.
"""

from typing import List, Optional, Tuple
from controllers.substation import SubstationController
from storage.audit_repository import AuditRepository


class TamperingSimulator:

    def __init__(self):
        self.audit_repo = AuditRepository()

    def tamper_share(
        self,
        controllers: List[SubstationController],
        controller_id: int,
        new_y: int
    ) -> Optional[Tuple[int, int]]:
        """
        Replaces a controller's share with a tampered (x, new_y) tuple.
        Returns the ORIGINAL share so the caller can restore it.
        """
        for c in controllers:
            if c.controller_id == controller_id:
                if c.share is None:
                    raise RuntimeError(f"Controller {controller_id} has no share to tamper with")

                original = c.share
                x, _ = original
                tampered = (x, new_y)
                c.assign_share(tampered)

                self.audit_repo.log_event(
                    event_type="SHARE_TAMPERED",
                    actor="SIMULATOR",
                    details={
                        "controller_id": controller_id,
                        "original_y": original[1],
                        "tampered_y": new_y
                    }
                )
                return original

        raise ValueError(f"Controller {controller_id} not found")

    def restore_share(
        self,
        controllers: List[SubstationController],
        controller_id: int,
        original: Tuple[int, int]
    ):
        """Restores a previously tampered share."""
        for c in controllers:
            if c.controller_id == controller_id:
                c.assign_share(original)
                return
        raise ValueError(f"Controller {controller_id} not found")
