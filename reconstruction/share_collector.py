"""
Collects and validates shares from controllers before reconstruction.
"""

from typing import List, Tuple, Mapping

from controllers.substation import SubstationController
from authentication.authenticator import Authenticator
from security.share_integrity import ShareIntegrity
from storage.audit_repository import AuditRepository

Share = Tuple[int, int]

class ShareCollector:

    def __init__(self):
        self.integrity_checker = ShareIntegrity()
        self.authenticator = Authenticator()
        self.audit_repo = AuditRepository()

    def collect_shares(
        self,
        controllers: List[SubstationController],
        tokens: Mapping[int, str],
        key_version: int,
        skip_auth: bool = False,
        audit_events: list | None = None,
    ) -> List[Share]:
        """
        Collect valid shares from authenticated, online controllers.
        """
        collected_shares: List[Share] = []
        processed_controllers = set()

        def _record_event(event_type: str, actor: str, details: dict):
            if audit_events is not None:
                audit_events.append((event_type, actor, details))
            else:
                self.audit_repo.log_event(
                    event_type=event_type,
                    actor=actor,
                    details=details,
                )

        for controller in controllers:
            # 1. Check whether the controller is online.
            if not controller.is_online:
                continue

            # 2. Check whether a share exists.
            share = controller.share
            if share is None:
                continue

            controller_id = controller.controller_id

            # 3. Prevent duplicate controller submissions.
            if controller_id in processed_controllers:
                _record_event(
                    "DUPLICATE_SHARE_SUBMISSION",
                    f"CONTROLLER-{controller_id}",
                    {"key_version": key_version},
                )
                continue
            processed_controllers.add(controller_id)

            # 4. Authenticate the controller (or enforce pre-verified token presence).
            token = tokens.get(controller_id)
            if skip_auth:
                if token is None:
                    continue
            elif token is None or not self.authenticator.verify_identity(controller_id, token):
                _record_event(
                    "AUTHENTICATION_FAILED",
                    f"CONTROLLER-{controller_id}",
                    {"key_version": key_version},
                )
                continue

            # 5. Verify share structure.
            if (
                not isinstance(share, tuple)
                or len(share) != 2
                or not all(type(value) is int for value in share)
            ):
                _record_event(
                    "MALFORMED_SHARE",
                    f"CONTROLLER-{controller_id}",
                    {"key_version": key_version},
                )
                continue

            x, y = share

            # Share coordinate must match its controller ID.
            if x != controller_id:
                _record_event(
                    "SHARE_COORDINATE_MISMATCH",
                    f"CONTROLLER-{controller_id}",
                    {"key_version": key_version, "expected": controller_id, "received": x},
                )
                continue

            # 6. Verify share integrity.
            is_valid = self.integrity_checker.verify_share(
                key_version=key_version,
                controller_id=controller_id,
                share=share
            )
            if not is_valid:
                _record_event(
                    "SHARE_INTEGRITY_FAILED",
                    f"CONTROLLER-{controller_id}",
                    {"key_version": key_version},
                )
                continue

            # 7. Collect the validated share.
            collected_shares.append(share)

        return collected_shares