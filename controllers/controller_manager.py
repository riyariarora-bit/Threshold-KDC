# """
# Manages the group of Substation Controllers in the microgrid.
# """

# from typing import List
# from controllers.substation import SubstationController
# from controllers.controller_registry import ControllerRegistry
# from storage.controller_repository import ControllerRepository

# class ControllerManager:
#     def __init__(self):
#         self.registry = ControllerRegistry()
#         self.repo = ControllerRepository()
#         self.controllers: List[SubstationController] = []

#     def initialize_controllers(self):
#         """
#         Creates the 5 controllers in the database and loads them into memory.
#         """
#         # Check if they already exist in the database
#         existing = self.repo.get_all()
        
#         if not existing:
#             # Create them in the database
#             for i in range(5):
#                 name = f"Substation-{chr(65 + i)}"
#                 self.repo.create_controller(i + 1, name, "ONLINE")
                
#         # Load them into memory
#         self.controllers = self.registry.load_controllers()
#         return self.controllers

#     def set_controller_offline(self, controller_id: int):
#         """Takes a specific controller offline and updates the DB."""
#         for c in self.controllers:
#             if c.controller_id == controller_id:
#                 c.go_offline()
#                 self.registry.update_controller_status(c)
#                 return
#         raise ValueError(f"Controller {controller_id} not found")

#     def set_controller_online(self, controller_id: int):
#         """Brings a specific controller back online and updates the DB."""
#         for c in self.controllers:
#             if c.controller_id == controller_id:
#                 c.go_online()
#                 self.registry.update_controller_status(c)
#                 return
#         raise ValueError(f"Controller {controller_id} not found")

"""
Manages the group of Substation Controllers in the microgrid.
"""

from typing import List

import config
from controllers.substation import SubstationController
from controllers.controller_registry import ControllerRegistry
from storage.controller_repository import ControllerRepository


class ControllerManager:

    def __init__(self):
        self.registry = ControllerRegistry()
        self.repo = ControllerRepository()
        self.controllers: List[SubstationController] = []

    def initialize_controllers(self) -> List[SubstationController]:
        """
        Ensures all configured controllers exist in the database
        and loads them into memory.
        """

        # Get existing controllers from the database.
        existing = self.repo.get_all()

        # Collect existing controller IDs.
        existing_ids = {controller.id for controller in existing}

        # Create only the missing controllers.
        for i in range(config.NUM_CONTROLLERS):
            controller_id = i + 1

            if controller_id not in existing_ids:
                name = f"Substation-{chr(65 + i)}"

                self.repo.create_controller(
                    controller_id=controller_id,
                    name=name,
                    status="ONLINE"
                )

        # Load controllers into memory.
        self.controllers = self.registry.load_controllers()

        # Verify that all configured controllers were loaded.
        if len(self.controllers) != config.NUM_CONTROLLERS:
            raise RuntimeError(
                f"Expected {config.NUM_CONTROLLERS} controllers, "
                f"but loaded {len(self.controllers)}"
            )

        return self.controllers

    def set_controller_offline(self, controller_id: int):
        """Takes a specific controller offline and updates the DB."""

        for c in self.controllers:
            if c.controller_id == controller_id:
                c.go_offline()
                self.registry.update_controller_status(c)
                return

        raise ValueError(f"Controller {controller_id} not found")

    def set_controller_online(self, controller_id: int):
        """Brings a specific controller back online and updates the DB."""

        for c in self.controllers:
            if c.controller_id == controller_id:
                c.go_online()
                self.registry.update_controller_status(c)
                return

        raise ValueError(f"Controller {controller_id} not found")
