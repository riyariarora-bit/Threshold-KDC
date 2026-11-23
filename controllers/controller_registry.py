"""
Bridges the database records with in-memory SubstationController objects.
"""

from typing import List
from controllers.substation import SubstationController
from storage.controller_repository import ControllerRepository

class ControllerRegistry:
    def __init__(self):
        self.repo = ControllerRepository()

    def load_controllers(self) -> List[SubstationController]:
        """
        Fetches all controllers from the database and converts them
        into SubstationController objects.
        """
        db_controllers = self.repo.get_all()
        
        in_memory_controllers = []
        for db_c in db_controllers:
            controller = SubstationController(
                controller_id=db_c.id,
                name=db_c.name,
                is_online=(db_c.status == "ONLINE")
            )
            in_memory_controllers.append(controller)
            
        return in_memory_controllers

    def update_controller_status(self, controller: SubstationController):
        """
        Updates the database with the current online/offline status of a controller.
        """
        status = "ONLINE" if controller.is_online else "OFFLINE"
        self.repo.update_status(controller.controller_id, status)