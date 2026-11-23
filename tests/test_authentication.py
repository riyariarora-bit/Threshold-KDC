import pytest
from authentication.authenticator import Authenticator
from authentication.authorization import Authorizer
from security.access_control import AccessControl

def test_authenticator_valid_token():
    assert Authenticator.verify_identity(1, "token-sub-a") is True

def test_authenticator_invalid_token():
    assert Authenticator.verify_identity(1, "wrong-token") is False
    assert Authenticator.verify_identity(99, "token-sub-a") is False

def test_authorizer_permissions():
    # Substations are allowed to provide shares and request reconstruction
    assert Authorizer.is_allowed(1, "PROVIDE_SHARE") is True
    assert Authorizer.is_allowed(1, "REQUEST_RECONSTRUCTION") is True
    
    # They are not allowed to do admin actions
    assert Authorizer.is_allowed(1, "DELETE_DATABASE") is False

def test_access_control_maintenance():
    ac = AccessControl()
    
    # System starts accessible
    assert ac.is_system_accessible() is True
    
    # Turn on maintenance
    ac.set_maintenance_mode(True)
    assert ac.is_system_accessible() is False

def test_access_control_lockout():
    ac = AccessControl()
    
    # Initially not locked out
    assert ac.is_locked_out(1) is False
    
    # Record max failed attempts
    ac.record_failed_attempt(1)
    ac.record_failed_attempt(1)
    ac.record_failed_attempt(1)
    
    # Now locked out
    assert ac.is_locked_out(1) is True
    
    # Reset attempts
    ac.reset_attempts(1)
    assert ac.is_locked_out(1) is False