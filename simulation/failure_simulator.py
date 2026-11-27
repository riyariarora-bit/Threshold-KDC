"""
Simulates controller failures and recoveries in the microgrid.
"""

from typing import List
from controllers.substation import SubstationController
from controllers.controller_registry import ControllerRegistry
from storage.audit_repository import AuditRepository


class FailureSimulator:

    def __init__(self):
        self.registry = ControllerRegistry()
        self.audit_repo = AuditRepository()

    def take_offline(self, controllers: List[SubstationController], controller_ids: List[int]) -> List[SubstationController]:
        """
        Takes specific controllers offline and updates the DB.
        Returns the list of controllers that were actually taken offline.
        """
        affected = []
        for cid in controller_ids:
            for c in controllers:
                if c.controller_id == cid and c.is_online:
                    c.go_offline()
                    self.registry.update_controller_status(c)
                    self.audit_repo.log_event(
                        event_type="CONTROLLER_OFFLINE",
                        actor=f"SIMULATOR",
                        details={"controller_id": cid}
                    )
                    affected.append(c)
                    break
        return affected

    def bring_online(self, controllers: List[SubstationController], controller_ids: List[int]) -> List[SubstationController]:
        """
        Brings specific controllers back online and updates the DB.
        """
        affected = []
        for cid in controller_ids:
            for c in controllers:
                if c.controller_id == cid and not c.is_online:
                    c.go_online()
                    self.registry.update_controller_status(c)
                    self.audit_repo.log_event(
                        event_type="CONTROLLER_ONLINE",
                        actor="SIMULATOR",
                        details={"controller_id": cid}
                    )
                    affected.append(c)
                    break
        return affected
