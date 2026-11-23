"""
Handles database operations for Substation Controllers.
"""

from typing import List
from storage.database import get_supabase
from storage.models import ControllerModel

class ControllerRepository:
    def __init__(self):
        self.supabase = get_supabase()
        self.table = "controllers"

    def create_controller(self, controller_id: int, name: str, status: str = "ONLINE") -> ControllerModel:
        """Inserts a new controller into the database."""
        data = {
            "id": controller_id,
            "name": name,
            "status": status
        }
        response = self.supabase.table(self.table).insert(data).execute()
        
        if not response.data:
            raise RuntimeError(f"Failed to create controller {name}")
            
        return ControllerModel(**response.data[0])

    def update_status(self, controller_id: int, status: str) -> ControllerModel:
        """Updates a controller's status (ONLINE / OFFLINE)."""
        if status not in ("ONLINE", "OFFLINE"):
            raise ValueError("Status must be ONLINE or OFFLINE")
            
        response = self.supabase.table(self.table).update({"status": status}).eq("id", controller_id).execute()
        
        if not response.data:
            raise RuntimeError(f"Controller {controller_id} not found")
            
        return ControllerModel(**response.data[0])

    def get_all(self) -> List[ControllerModel]:
        """Fetches all controllers from the database."""
        response = self.supabase.table(self.table).select("*").order("id").execute()
        return [ControllerModel(**row) for row in response.data]

    def get_by_id(self, controller_id: int) -> ControllerModel | None:
        """Fetches a single controller by its ID."""
        response = self.supabase.table(self.table).select("*").eq("id", controller_id).execute()
        if not response.data:
            return None
        return ControllerModel(**response.data[0])