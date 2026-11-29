from unittest.mock import MagicMock, patch
import pytest

import config
from controllers.substation import SubstationController
from crypto.key_encoding import int_to_bytes
from crypto.shamir import split_secret
from reconstruction.reconstruction_manager import ReconstructionManager
from security.access_control import access_control


@pytest.fixture(autouse=True)
def reset_access_control():
    access_control.maintenance_mode = False
    access_control.failed_attempts.clear()
    yield
    access_control.maintenance_mode = False
    access_control.failed_attempts.clear()


def _build_manager(secret_int: int):
    shares = split_secret(secret_int, config.NUM_CONTROLLERS, config.THRESHOLD, config.PRIME_P)
    controllers = [
        SubstationController(i, f"Substation-{chr(64 + i)}", True, shares[i - 1])
        for i in range(1, config.NUM_CONTROLLERS + 1)
    ]

    rm = ReconstructionManager.__new__(ReconstructionManager)
    rm.key_repo = MagicMock()
    rm.key_repo.get_active_key.return_value = MagicMock(version=1)
    rm.audit_repo = MagicMock()
    rm.collector = MagicMock()
    rm.collector.integrity_checker = MagicMock()

    def _collect(controllers, tokens, key_version, skip_auth=False, audit_events=None):
        collected = []
        for c in controllers:
            if c.is_online and c.controller_id in tokens:
                collected.append(c.share)
        return collected

    rm.collector.collect_shares.side_effect = _collect
    return rm, controllers


def _valid_tokens():
    return {
        1: "token-sub-a",
        2: "token-sub-b",
        3: "token-sub-c",
        4: "token-sub-d",
        5: "token-sub-e",
    }


def test_pipeline_input_validation_blocks_invalid_payload():
    rm, controllers = _build_manager(123456)
    with pytest.raises(RuntimeError, match="Invalid input format"):
        rm.reconstruct_master_key(controllers, {1: "   "})

    rm.audit_repo.log_event.assert_called_once()
    assert rm.audit_repo.log_event.call_args.kwargs["event_type"] == "INPUT_VALIDATION_FAILED"


def test_pipeline_maintenance_mode_blocks_reconstruction():
    rm, controllers = _build_manager(123456)
    access_control.set_maintenance_mode(True)

    with pytest.raises(RuntimeError, match="maintenance mode"):
        rm.reconstruct_master_key(controllers, _valid_tokens())

    rm.audit_repo.log_event.assert_called_once()
    assert rm.audit_repo.log_event.call_args.kwargs["event_type"] == "SYSTEM_MAINTENANCE_BLOCK"


def test_pipeline_lockout_after_three_failed_attempts():
    rm, controllers = _build_manager(123456)
    bad_tokens = _valid_tokens()
    bad_tokens[1] = "wrong-token"
    bad_tokens[2] = "wrong-token"
    bad_tokens[3] = "wrong-token"

    for _ in range(3):
        with pytest.raises(RuntimeError, match="Threshold not met"):
            rm.reconstruct_master_key(controllers, bad_tokens)

    assert access_control.is_locked_out(1) is True

    # Even with valid tokens now, locked-out controllers 1, 2, 3 are blocked
    with pytest.raises(RuntimeError, match="Threshold not met"):
        rm.reconstruct_master_key(controllers, _valid_tokens())

    logged_events = [c.kwargs["event_type"] for c in rm.audit_repo.log_event.call_args_list]
    assert "AUTH_LOCKOUT" in logged_events


def test_pipeline_authorization_failure_blocks_controller():
    rm, controllers = _build_manager(123456)
    with patch("reconstruction.reconstruction_manager.Authorizer.is_allowed", side_effect=lambda cid, _: cid not in (1, 2, 3)):
        with pytest.raises(RuntimeError, match="Threshold not met"):
            rm.reconstruct_master_key(controllers, _valid_tokens())

    logged_events = [c.kwargs["event_type"] for c in rm.audit_repo.log_event.call_args_list]
    assert logged_events.count("AUTHORIZATION_FAILED") == 3
    assert logged_events[-1] == "THRESHOLD_NOT_MET"


def test_pipeline_success_and_final_audit_order():
    secret = 9876543210987654321
    rm, controllers = _build_manager(secret)
    tokens = _valid_tokens()
    tokens[1] = "wrong-token"  # 1 auth failure, 4 valid remaining

    key_bytes, used = rm.reconstruct_master_key_with_count(controllers, tokens)
    assert key_bytes == int_to_bytes(secret, 32)
    assert used == 4

    logged_events = [c.kwargs["event_type"] for c in rm.audit_repo.log_event.call_args_list]
    assert logged_events == ["AUTHENTICATION_FAILED", "THRESHOLD_MET"]
