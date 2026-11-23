import pytest
from storage.database import get_supabase
from storage.audit_repository import AuditRepository
from storage.models import AuditLogModel
from postgrest.exceptions import APIError

supabase = get_supabase()
audit_repo = AuditRepository()

# @pytest.fixture(autouse=True)
# def clean_audit_logs():
#     # We have to use raw SQL or service_role to delete because of the trigger
#     # For testing, we can drop the trigger temporarily, delete, and recreate it.
#     supabase.rpc("clean_audit_logs_for_testing").execute()
#     yield

def test_log_event():
    log = audit_repo.log_event(
        event_type="SYSTEM_INIT",
        actor="KDC_MANAGER",
        details={"key_version": 1}
    )
    
    assert isinstance(log, AuditLogModel)
    assert log.event_type == "SYSTEM_INIT"
    assert log.actor == "KDC_MANAGER"
    assert log.details["key_version"] == 1
    assert log.timestamp is not None

def test_audit_logs_are_immutable():
    # 1. Create a log
    log = audit_repo.log_event("TEST_EVENT", "TEST_ACTOR")
    
    # 2. Attempt to UPDATE the log via Supabase
    with pytest.raises(APIError, match="append-only"):
        supabase.table("audit_logs").update({"actor": "HACKER"}).eq("id", log.id).execute()
        
    # 3. Attempt to DELETE the log via Supabase
    with pytest.raises(APIError, match="append-only"):
        supabase.table("audit_logs").delete().eq("id", log.id).execute()

def test_get_logs_by_event():
    audit_repo.log_event("EVENT_A", "ACTOR_1")
    audit_repo.log_event("EVENT_B", "ACTOR_2")
    audit_repo.log_event("EVENT_A", "ACTOR_3")
    
    logs = audit_repo.get_logs_by_event("EVENT_A")
    assert len(logs) == 2
    assert all(log.event_type == "EVENT_A" for log in logs)