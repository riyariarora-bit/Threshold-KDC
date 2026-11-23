# import pytest
# from unittest.mock import patch
# import config
# from kdc.kdc_manager import KDCManager
# from storage.database import get_supabase

# supabase = get_supabase()

# @pytest.fixture(autouse=True)
# def clean_database():
#     """
#     Cleans the database before every test.
#     """
#     # Use the RPC to clean audit logs (bypassing immutability trigger)
#     supabase.rpc("clean_audit_logs_for_testing").execute()
#     supabase.table("share_assignments").delete().neq("id", 0).execute()
#     supabase.table("key_metadata").delete().neq("version", 0).execute()
#     supabase.table("controllers").delete().neq("id", 0).execute()
#     yield

import pytest
from unittest.mock import patch
import config
from kdc.kdc_manager import KDCManager
from storage.database import get_supabase

supabase = get_supabase()

@pytest.fixture(autouse=True)
def clean_database():
    """
    Cleans the database before every test.
    """
    # Use the RPC to clean audit logs (bypassing immutability trigger)
    supabase.rpc("clean_audit_logs_for_testing").execute()
    
    # Clean the other tables using the neq (not equal) trick
    supabase.table("share_assignments").delete().neq("id", 0).execute()
    supabase.table("key_metadata").delete().neq("version", 0).execute()
    supabase.table("controllers").delete().neq("id", 0).execute()
    yield
def test_kdc_initialization():
    kdc = KDCManager()
    controllers = kdc.initialize_system()
    
    # 1. Local state checks
    assert len(controllers) == config.NUM_CONTROLLERS
    assert kdc.master_key is not None
    assert len(kdc.master_key.raw_bytes) == 32
    
    # 2. Database checks
    # Verify key metadata was saved
    key_meta = kdc.key_repo.get_active_key()
    assert key_meta is not None
    assert key_meta.threshold == 3
    
    # Verify controllers were saved
    db_controllers = kdc.controller_manager.repo.get_all()
    assert len(db_controllers) == 5
    assert db_controllers[0].name == "Substation-A"
    
    # Verify share assignments were saved
   
    assignments = kdc.share_distributor.share_repo.get_assignments_for_key(1)
    assert len(assignments) == 5
    assert all(len(a.integrity_hash) == 64 for a in assignments) # SHA-256 length
    
    # Verify audit logs were written
    logs = kdc.audit_repo.get_logs_by_event("SYSTEM_INIT")
    assert len(logs) == 1

def test_kdc_cannot_initialize_twice():
    kdc = KDCManager()
    kdc.initialize_system()
    
    with pytest.raises(RuntimeError, match="already initialized"):
        kdc.initialize_system()

def test_failed_initialization_does_not_commit_state():
    kdc = KDCManager()

    with patch(
        "kdc.kdc_manager.split_secret",
        side_effect=RuntimeError("Simulated failure")
    ):
        with pytest.raises(RuntimeError):
            kdc.initialize_system()

    assert kdc.master_key is None
    assert kdc.controllers == []