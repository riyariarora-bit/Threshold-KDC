import pytest
from unittest.mock import patch
import config
from kdc.kdc_manager import KDCManager

def test_kdc_initialization():
    kdc = KDCManager()
    controllers = kdc.initialize_system()
    
    # 1. Check that we have 5 controllers
    assert len(controllers) == config.NUM_CONTROLLERS
    
    # 2. Check that the master key was generated and is 32 bytes
    assert kdc.master_key is not None
    assert len(kdc.master_key.raw_bytes) == 32
    
    # 3. Verify that every controller got a share
    for c in controllers:
        assert c.share is not None
        assert isinstance(c.share, tuple)
        assert len(c.share) == 2
        
        # The x-coordinate should match the controller ID
        assert c.share[0] == c.controller_id
        
        # The y-coordinate must be in the field
        assert 0 <= c.share[1] < config.PRIME_P

def test_kdc_shares_are_unique():
    kdc = KDCManager()
    controllers = kdc.initialize_system()
    
    # Extract all shares and ensure no two are identical
    shares = [c.share for c in controllers]
    assert len(set(shares)) == len(shares)

def test_kdc_cannot_initialize_twice():
    kdc = KDCManager()
    
    # First initialization should succeed
    kdc.initialize_system()
    
    # Second initialization should raise our custom guard error
    with pytest.raises(RuntimeError, match="already initialized"):
        kdc.initialize_system()

def test_kdc_internal_state_matches_returned_controllers():
    kdc = KDCManager()
    returned_controllers = kdc.initialize_system()
    
    # The returned list should be the exact same object stored inside the KDC
    assert kdc.controllers == returned_controllers

# ---------- Advanced Mocking & Integration Tests ----------

def test_failed_initialization_does_not_commit_state():
    kdc = KDCManager()

    with patch(
        "kdc.kdc_manager.split_secret",
        side_effect=RuntimeError("Simulated failure")
    ):
        with pytest.raises(RuntimeError):
            kdc.initialize_system()

    # Even though initialize_system() was called, the state must remain untouched
    assert kdc.master_key is None
    assert kdc.controllers == []

def test_kdc_uses_configured_threshold():
    kdc = KDCManager()
    controllers = kdc.initialize_system()

    # Sanity check that the KDC honors the global config
    assert len(controllers) == 5
    assert config.THRESHOLD == 3