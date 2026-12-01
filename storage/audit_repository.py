"""
Handles database operations for Audit Logs.
Note: Due to database triggers, this table is append-only (immutable).
"""

from typing import List
import json
from storage.database import get_supabase
from storage.models import AuditLogModel

class AuditRepository:
    def __init__(self):
        self.supabase = get_supabase()
        self.table = "audit_logs"

    def log_event(self, event_type: str, actor: str, details: dict = None) -> AuditLogModel:
        """
        Appends a new event to the audit log.
        """
        if details is None:
            details = {}
            
        data = {
            "event_type": event_type,
            "actor": actor,
            "details": details
        }
        
        response = self.supabase.table(self.table).insert(data).execute()
        
        if not response.data:
            raise RuntimeError(f"Failed to write audit log: {event_type}")
            
        return AuditLogModel(**response.data[0])

    def get_all_logs(self) -> List[AuditLogModel]:
        """Fetches all audit logs, ordered by newest first."""
        response = self.supabase.table(self.table).select("*").order("timestamp", desc=True).execute()
        return [AuditLogModel(**row) for row in response.data]

    def get_logs_by_event(self, event_type: str) -> List[AuditLogModel]:
        """Fetches logs filtered by a specific event type."""
        response = self.supabase.table(self.table).select("*").eq("event_type", event_type).execute()
        return [AuditLogModel(**row) for row in response.data]