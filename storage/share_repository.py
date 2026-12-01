"""
Handles database operations for Share Assignments.
"""

from typing import List
from storage.database import get_supabase
from storage.models import ShareAssignmentModel

class ShareRepository:
    def __init__(self):
        self.supabase = get_supabase()
        self.table = "share_assignments"

    def record_assignment(self, key_version: int, controller_id: int, integrity_hash: str) -> ShareAssignmentModel:
        """
        Records that a controller was assigned a share for a key version.
        The database enforces UNIQUE(key_version, controller_id).
        """
        data = {
            "key_version": key_version,
            "controller_id": controller_id,
            "integrity_hash": integrity_hash
        }
        response = self.supabase.table(self.table).insert(data).execute()
        
        if not response.data:
            raise RuntimeError(f"Failed to record share for controller {controller_id}")
            
        return ShareAssignmentModel(**response.data[0])

    def get_assignments_for_key(self, key_version: int) -> List[ShareAssignmentModel]:
        """Fetches all share assignments for a specific key version."""
        response = self.supabase.table(self.table).select("*").eq("key_version", key_version).execute()
        return [ShareAssignmentModel(**row) for row in response.data]

    def get_assignments_for_controller(self, controller_id: int) -> List[ShareAssignmentModel]:
        """Fetches all share assignments for a specific controller."""
        response = self.supabase.table(self.table).select("*").eq("controller_id", controller_id).execute()
        return [ShareAssignmentModel(**row) for row in response.data]