"""
Coordinates the reconstruction of the master key from controller shares.
Implements the layered security pipeline with audit logging as the final layer.
"""

from typing import List, Mapping
import config

from reconstruction.share_collector import ShareCollector
from reconstruction.threshold_validator import ThresholdValidator
from crypto.lagrange import reconstruct_secret
from crypto.key_encoding import int_to_bytes
from storage.audit_repository import AuditRepository
from storage.key_repository import KeyRepository

from security.access_control import access_control
from security.input_validation import InputValidator
from authentication.authenticator import Authenticator
from authentication.authorization import Authorizer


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
        Executes the full security pipeline before reconstructing the key,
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
        Executes the full security pipeline:
          1. Input validation
          2. Access control (maintenance mode)
          3. Rate-limiting / lockout, authentication & authorization
          4. Share collection & SHA-256 integrity verification
          5. Threshold validation & Lagrange/EEA reconstruction
          6. Security audit logging (final layer)
        Returns (key_bytes, shares_used).
        """
        audit_events: list[tuple[str, str, dict]] = []

        try:
            # 1. INPUT VALIDATION
            try:
                if not isinstance(tokens, Mapping):
                    raise TypeError("Tokens must be a mapping")
                for cid, token in tokens.items():
                    InputValidator.validate_controller_id(cid)
                    InputValidator.validate_token(token)
            except (TypeError, ValueError) as e:
                audit_events.append(("INPUT_VALIDATION_FAILED", "API", {"error": str(e)}))
                raise RuntimeError(f"Invalid input format: {e}")

            # 2. ACCESS CONTROL (Maintenance Mode)
            if not access_control.is_system_accessible():
                audit_events.append(("SYSTEM_MAINTENANCE_BLOCK", "API", {}))
                raise RuntimeError("System is currently in maintenance mode.")

            # 3. AUTHENTICATION, RATE LIMITING & AUTHORIZATION
            valid_tokens: dict[int, str] = {}
            for cid, token in tokens.items():
                if access_control.is_locked_out(cid):
                    audit_events.append(("AUTH_LOCKOUT", f"CONTROLLER-{cid}", {}))
                    continue

                if not Authenticator.verify_identity(cid, token):
                    access_control.record_failed_attempt(cid)
                    audit_events.append(("AUTHENTICATION_FAILED", f"CONTROLLER-{cid}", {}))
                    continue

                if not Authorizer.is_allowed(cid, "REQUEST_RECONSTRUCTION"):
                    audit_events.append(("AUTHORIZATION_FAILED", f"CONTROLLER-{cid}", {}))
                    continue

                access_control.reset_attempts(cid)
                valid_tokens[cid] = token

            # 4. SHARE COLLECTION & INTEGRITY (SHA-256)
            active_key = self.key_repo.get_active_key()
            if not active_key:
                raise RuntimeError("No active key version found in the database")

            shares = self.collector.collect_shares(
                controllers=controllers,
                tokens=valid_tokens,
                key_version=active_key.version,
                skip_auth=True,
                audit_events=audit_events,
            )

            # 5. THRESHOLD VALIDATION & RECONSTRUCTION
            if not ThresholdValidator.has_enough_shares(shares):
                audit_events.append((
                    "THRESHOLD_NOT_MET",
                    "RECONSTRUCTION_MANAGER",
                    {
                        "key_version": active_key.version,
                        "collected": len(shares),
                        "required": config.THRESHOLD,
                    },
                ))
                raise RuntimeError(
                    f"Threshold not met. Need {config.THRESHOLD} shares, "
                    f"but only have {len(shares)} valid shares."
                )

            secret_int = reconstruct_secret(shares, config.PRIME_P)

            audit_events.append((
                "THRESHOLD_MET",
                "RECONSTRUCTION_MANAGER",
                {
                    "key_version": active_key.version,
                    "shares_used": len(shares),
                },
            ))

            return int_to_bytes(secret_int, length=32), len(shares)

        finally:
            # 6. SECURITY AUDIT LOGGING (Final Layer)
            for event_type, actor, details in audit_events:
                self.audit_repo.log_event(
                    event_type=event_type,
                    actor=actor,
                    details=details,
                )