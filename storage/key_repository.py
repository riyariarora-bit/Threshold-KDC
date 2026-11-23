"""
Handles database operations for Key Metadata.
"""

from typing import List
from storage.database import get_supabase
from storage.models import KeyMetadataModel

class KeyRepository:
    def __init__(self):
        self.supabase = get_supabase()
        self.table = "key_metadata"

    def create_key_version(self, version: int, threshold: int, total_shares: int, status: str = "ACTIVE") -> KeyMetadataModel:
        """
        Inserts a new key version into the database.
        Note: The database enforces that only ONE key can be ACTIVE at a time.
        """
        data = {
            "version": version,
            "threshold": threshold,
            "total_shares": total_shares,
            "status": status
        }
        response = self.supabase.table(self.table).insert(data).execute()
        
        if not response.data:
            raise RuntimeError(f"Failed to create key version {version}")
            
        return KeyMetadataModel(**response.data[0])

    def revoke_key_version(self, version: int) -> KeyMetadataModel:
        """Sets the status of a specific key version to REVOKED."""
        response = self.supabase.table(self.table).update({"status": "REVOKED"}).eq("version", version).execute()
        
        if not response.data:
            raise RuntimeError(f"Key version {version} not found")
            
        return KeyMetadataModel(**response.data[0])

    def get_active_key(self) -> KeyMetadataModel | None:
        """Fetches the currently ACTIVE key version, if one exists."""
        response = self.supabase.table(self.table).select("*").eq("status", "ACTIVE").execute()
        if not response.data:
            return None
        return KeyMetadataModel(**response.data[0])

    def get_all(self) -> List[KeyMetadataModel]:
        """Fetches all key versions."""
        response = self.supabase.table(self.table).select("*").order("version").execute()
        return [KeyMetadataModel(**row) for row in response.data]