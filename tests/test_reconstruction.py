import pytest
from storage.database import get_supabase
from kdc.kdc_manager import KDCManager
from reconstruction.reconstruction_manager import ReconstructionManager
from security.access_control import access_control

supabase = get_supabase()

@pytest.fixture(autouse=True)
def clean_database():
    """Cleans the database and resets access control state before every test."""
    access_control.maintenance_mode = False
    access_control.failed_attempts.clear()

    supabase.rpc("clean_audit_logs_for_testing").execute()
    supabase.table("share_assignments").delete().neq("id", 0).execute()
    supabase.table("key_metadata").delete().neq("version", 0).execute()
    supabase.table("controllers").delete().neq("id", 0).execute()
    yield

def get_valid_tokens():
    """Helper to generate valid tokens for all 5 controllers."""
    return {
        1: "token-sub-a",
        2: "token-sub-b",
        3: "token-sub-c",
        4: "token-sub-d",
        5: "token-sub-e"
    }

def test_full_reconstruction_success():
    """Proves the key can be reconstructed with all 5 controllers."""
    kdc = KDCManager()
    controllers = kdc.initialize_system()
    original_key_bytes = kdc.master_key.raw_bytes
    
    recon_manager = ReconstructionManager()
    tokens = get_valid_tokens()
    
    reconstructed = recon_manager.reconstruct_master_key(controllers, tokens)
    assert reconstructed == original_key_bytes

def test_reconstruction_with_offline_controllers():
    """Proves the system survives when 2 controllers go offline (3-of-5 threshold)."""
    kdc = KDCManager()
    controllers = kdc.initialize_system()
    original_key_bytes = kdc.master_key.raw_bytes
    
    recon_manager = ReconstructionManager()
    tokens = get_valid_tokens()
    
    # Take 2 controllers offline
    controllers[0].go_offline()
    controllers[1].go_offline()
    
    reconstructed = recon_manager.reconstruct_master_key(controllers, tokens)
    assert reconstructed == original_key_bytes

def test_reconstruction_fails_below_threshold():
    """Proves reconstruction fails if 3 controllers are offline (only 2 left)."""
    kdc = KDCManager()
    controllers = kdc.initialize_system()
    
    recon_manager = ReconstructionManager()
    tokens = get_valid_tokens()
    
    # Take 3 controllers offline
    controllers[0].go_offline()
    controllers[1].go_offline()
    controllers[2].go_offline()
    
    with pytest.raises(RuntimeError, match="Threshold not met"):
        recon_manager.reconstruct_master_key(controllers, tokens)

def test_reconstruction_fails_with_invalid_tokens():
    """Proves that bad authentication tokens block reconstruction."""
    kdc = KDCManager()
    controllers = kdc.initialize_system()
    
    recon_manager = ReconstructionManager()
    tokens = get_valid_tokens()
    
    # Corrupt 3 tokens (leaving only 2 valid ones)
    tokens[1] = "wrong-token"
    tokens[2] = "wrong-token"
    tokens[3] = "wrong-token"
    
    with pytest.raises(RuntimeError, match="Threshold not met"):
        recon_manager.reconstruct_master_key(controllers, tokens)

def test_reconstruction_fails_with_tampered_shares():
    """Proves that tampered shares are rejected by integrity checks."""
    kdc = KDCManager()
    controllers = kdc.initialize_system()
    
    recon_manager = ReconstructionManager()
    tokens = get_valid_tokens()
    
    # Tamper with 3 shares in memory (leaving only 2 valid ones)
    controllers[0].share = (1, 99999)
    controllers[1].share = (2, 99999)
    controllers[2].share = (3, 99999)
    
    with pytest.raises(RuntimeError, match="Threshold not met"):
        recon_manager.reconstruct_master_key(controllers, tokens)

# ---------- NEW: Resilience Test ----------

def test_reconstruction_with_one_tampered_share():
    """
    Proves resilience: If exactly 1 share is tampered with, the integrity 
    checker drops it, and the remaining 4 valid shares still reconstruct the key.
    """
    kdc = KDCManager()
    controllers = kdc.initialize_system()
    original_key_bytes = kdc.master_key.raw_bytes
    
    recon_manager = ReconstructionManager()
    tokens = get_valid_tokens()
    
    # Tamper with ONLY 1 share
    controllers[0].share = (1, 99999)
    
    # Should still succeed because 4 valid shares remain
    reconstructed = recon_manager.reconstruct_master_key(controllers, tokens)
    assert reconstructed == original_key_bytes