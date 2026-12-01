
import pytest
from postgrest.exceptions import APIError
from storage.database import get_supabase

supabase = get_supabase()

@pytest.fixture(autouse=True)
def clean_database():
    """
    Cleans all tables before each test.
    WARNING: This will wipe all data in your Supabase tables.
    Only run this against a dedicated test project!
    """
    # Delete all rows (using neq with 0 as a 'delete all' trick)
    supabase.table("share_assignments").delete().neq("id", 0).execute()
    # supabase.table("audit_logs").delete().neq("id", 0).execute()
    supabase.rpc("clean_audit_logs_for_testing").execute()
    supabase.table("key_metadata").delete().neq("version", 0).execute()
    supabase.table("controllers").delete().neq("id", 0).execute()
    yield
    # Optional: clean up after test too

def test_controller_status_constraint():
    # Valid insert
    supabase.table("controllers").insert({"id": 1, "name": "Sub-A", "status": "ONLINE"}).execute()
    
    # Invalid status should raise an APIError due to the CHECK constraint
    with pytest.raises(APIError):
        supabase.table("controllers").insert({"id": 2, "name": "Sub-B", "status": "BROKEN"}).execute()

def test_key_metadata_constraints():
    # Invalid threshold (less than 2)
    with pytest.raises(APIError):
        supabase.table("key_metadata").insert({"threshold": 1, "total_shares": 5, "status": "ACTIVE"}).execute()
        
    # Invalid threshold (greater than total_shares)
    with pytest.raises(APIError):
        supabase.table("key_metadata").insert({"threshold": 6, "total_shares": 5, "status": "ACTIVE"}).execute()

def test_share_assignment_uniqueness():
    # Setup prerequisites
    supabase.table("controllers").insert({"id": 1, "name": "Sub-A", "status": "ONLINE"}).execute()
    supabase.table("key_metadata").insert({"version": 1, "threshold": 3, "total_shares": 5, "status": "ACTIVE"}).execute()
    
    # First insert passes
    supabase.table("share_assignments").insert({"key_version": 1, "controller_id": 1, "integrity_hash": "hash123"}).execute()
    
    # Second insert violates the UNIQUE constraint
    with pytest.raises(APIError):
        supabase.table("share_assignments").insert({"key_version": 1, "controller_id": 1, "integrity_hash": "hash456"}).execute()

def test_one_active_key_version():
    # First active key passes
    supabase.table("key_metadata").insert({"version": 1, "threshold": 3, "total_shares": 5, "status": "ACTIVE"}).execute()
    
    # Second active key violates the partial unique index
    with pytest.raises(APIError):
        supabase.table("key_metadata").insert({"version": 2, "threshold": 3, "total_shares": 5, "status": "ACTIVE"}).execute()