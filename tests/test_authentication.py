
import pytest

from authentication.authenticator import Authenticator
from authentication.authorization import Authorizer
from security.access_control import AccessControl


# ==========================================
# AUTHENTICATOR TESTS
# ==========================================

def test_authenticator_valid_token():
    assert Authenticator.verify_identity(1, "token-sub-a") is True


def test_authenticator_invalid_token():
    assert Authenticator.verify_identity(1, "wrong-token") is False
    assert Authenticator.verify_identity(99, "token-sub-a") is False


def test_authenticator_all_valid_controllers():
    tokens = {
        1: "token-sub-a",
        2: "token-sub-b",
        3: "token-sub-c",
        4: "token-sub-d",
        5: "token-sub-e"
    }

    for controller_id, token in tokens.items():
        assert Authenticator.verify_identity(controller_id, token) is True


def test_authenticator_invalid_input():
    assert Authenticator.verify_identity("1", "token-sub-a") is False
    assert Authenticator.verify_identity(1, None) is False
    assert Authenticator.verify_identity(1, "") is False
    assert Authenticator.verify_identity(99, "some-token") is False


# ==========================================
# AUTHORIZER TESTS
# ==========================================

def test_authorizer_permissions():
    # Substations can provide shares and request reconstruction.
    assert Authorizer.is_allowed(1, "PROVIDE_SHARE") is True
    assert Authorizer.is_allowed(1, "REQUEST_RECONSTRUCTION") is True

    # Substations cannot perform administrative actions.
    assert Authorizer.is_allowed(1, "DELETE_DATABASE") is False


def test_authorizer_all_controllers():
    for controller_id in range(1, 6):
        assert Authorizer.is_allowed(
            controller_id, "PROVIDE_SHARE"
        ) is True

        assert Authorizer.is_allowed(
            controller_id, "REQUEST_RECONSTRUCTION"
        ) is True


def test_authorizer_unknown_controller():
    assert Authorizer.is_allowed(99, "PROVIDE_SHARE") is False


def test_authorizer_unknown_action():
    assert Authorizer.is_allowed(1, "UNKNOWN_ACTION") is False


# ==========================================
# ACCESS CONTROL TESTS
# ==========================================

def test_access_control_maintenance():
    ac = AccessControl()

    # System starts accessible.
    assert ac.is_system_accessible() is True

    # Turn on maintenance.
    ac.set_maintenance_mode(True)
    assert ac.is_system_accessible() is False


def test_access_control_lockout():
    ac = AccessControl()

    # Initially not locked out.
    assert ac.is_locked_out(1) is False

    # Record maximum failed attempts.
    ac.record_failed_attempt(1)
    ac.record_failed_attempt(1)
    ac.record_failed_attempt(1)

    # Controller should now be locked out.
    assert ac.is_locked_out(1) is True

    # Reset attempts.
    ac.reset_attempts(1)
    assert ac.is_locked_out(1) is False


def test_access_control_maintenance_toggle():
    ac = AccessControl()

    ac.set_maintenance_mode(True)
    assert ac.is_system_accessible() is False

    # Disable maintenance.
    ac.set_maintenance_mode(False)
    assert ac.is_system_accessible() is True


def test_access_control_independent_attempts():
    ac = AccessControl()

    # Two failed attempts for controller 1.
    ac.record_failed_attempt(1)
    ac.record_failed_attempt(1)

    # One failed attempt for controller 2.
    ac.record_failed_attempt(2)

    # Neither should be locked out at a threshold of three.
    assert ac.is_locked_out(1) is False
    assert ac.is_locked_out(2) is False


def test_access_control_reset_isolation():
    ac = AccessControl()

    # Both controllers reach the lockout threshold.
    for _ in range(3):
        ac.record_failed_attempt(1)
        ac.record_failed_attempt(2)

    assert ac.is_locked_out(1) is True
    assert ac.is_locked_out(2) is True

    # Reset only controller 1.
    ac.reset_attempts(1)

    assert ac.is_locked_out(1) is False
    assert ac.is_locked_out(2) is True
