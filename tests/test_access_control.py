import pytest
from security.access_control import AccessControl

def test_maintenance_mode_requires_bool():
    ac = AccessControl()
    with pytest.raises(TypeError):
        ac.set_maintenance_mode(1)
    with pytest.raises(TypeError):
        ac.set_maintenance_mode("yes")

def test_record_failed_attempt_rejects_bad_id():
    ac = AccessControl()
    with pytest.raises(ValueError):
        ac.record_failed_attempt(-1)
    with pytest.raises(ValueError):
        ac.record_failed_attempt(0)

def test_lockout_after_max_attempts():
    ac = AccessControl()
    for _ in range(ac.MAX_FAILED_ATTEMPTS):
        ac.record_failed_attempt(1)
    assert ac.is_locked_out(1) is True

def test_reset_is_idempotent():
    ac = AccessControl()
    ac.reset_attempts(1)
    ac.reset_attempts(1)
    assert ac.is_locked_out(1) is False