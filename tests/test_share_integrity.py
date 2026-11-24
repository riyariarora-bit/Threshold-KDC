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
    ControllerRepository().create_controller(1, "Substation-A")
    KeyRepository().create_key_version(1, 3, 5)

    checker = ShareIntegrity()
    share = (1, 12345)
    h = checker.compute_hash(share, key_version=1, controller_id=1)
    ShareRepository().record_assignment(1, 1, h)

    assert checker.verify_share(key_version=1, controller_id=1, share=share) is True

def test_tampered_share_fails_integrity():
    ControllerRepository().create_controller(1, "Substation-A")
    KeyRepository().create_key_version(1, 3, 5)

    checker = ShareIntegrity()
    original = (1, 12345)
    h = checker.compute_hash(original, key_version=1, controller_id=1)
    ShareRepository().record_assignment(1, 1, h)

    tampered = (1, 99999)
    assert checker.verify_share(key_version=1, controller_id=1, share=tampered) is False

def test_cross_version_replay_rejected():
    """A share hashed for version 1 must not verify for version 2."""
    ControllerRepository().create_controller(1, "Substation-A")
    KeyRepository().create_key_version(1, 3, 5)

    checker = ShareIntegrity()
    share = (1, 12345)
    h = checker.compute_hash(share, key_version=1, controller_id=1)
    ShareRepository().record_assignment(1, 1, h)

    assert checker.verify_share(key_version=1, controller_id=1, share=share) is True
    assert checker.verify_share(key_version=2, controller_id=1, share=share) is False

def test_mismatched_controller_rejected():
    ControllerRepository().create_controller(1, "Substation-A")
    ControllerRepository().create_controller(2, "Substation-B")
    KeyRepository().create_key_version(1, 3, 5)

    checker = ShareIntegrity()
    assert checker.verify_share(key_version=1, controller_id=2, share=(1, 12345)) is False

def test_missing_assignment_returns_false():
    ControllerRepository().create_controller(1, "Substation-A")
    checker = ShareIntegrity()
    assert checker.verify_share(key_version=1, controller_id=1, share=(1, 12345)) is False