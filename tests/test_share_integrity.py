import pytest
from storage.database import get_supabase
from security.share_integrity import ShareIntegrity
from storage.controller_repository import ControllerRepository
from storage.key_repository import KeyRepository
from storage.share_repository import ShareRepository

supabase = get_supabase()

@pytest.fixture(autouse=True)
def clean_database():
    supabase.rpc("clean_audit_logs_for_testing").execute()
    supabase.table("share_assignments").delete().neq("id", 0).execute()
    supabase.table("key_metadata").delete().neq("version", 0).execute()
    supabase.table("controllers").delete().neq("id", 0).execute()
    yield

def test_valid_share_integrity():
    # Setup DB
    controller_repo = ControllerRepository()
    key_repo = KeyRepository()
    share_repo = ShareRepository()
    integrity_checker = ShareIntegrity()
    
    controller_repo.create_controller(1, "Substation-A")
    key_repo.create_key_version(1, 3, 5)
    
    # Assign a share and save its hash
    original_share = (1, 12345)
    share_hash = integrity_checker.compute_hash(original_share)
    share_repo.record_assignment(1, 1, share_hash)
    
    # Verify it passes
    assert integrity_checker.verify_share(1, 1, original_share) is True

def test_tampered_share_fails_integrity():
    controller_repo = ControllerRepository()
    key_repo = KeyRepository()
    share_repo = ShareRepository()
    integrity_checker = ShareIntegrity()
    
    controller_repo.create_controller(1, "Substation-A")
    key_repo.create_key_version(1, 3, 5)
    
    original_share = (1, 12345)
    share_hash = integrity_checker.compute_hash(original_share)
    share_repo.record_assignment(1, 1, share_hash)
    
    # Tamper with the share in memory
    tampered_share = (1, 12346) # Changed the y-coordinate
    
    # Verify it fails
    assert integrity_checker.verify_share(1, 1, tampered_share) is False