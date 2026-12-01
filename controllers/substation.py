"""
Defines a single Substation Controller in the microgrid.
"""

from dataclasses import dataclass
from typing import Optional, Tuple

@dataclass
class SubstationController:
    controller_id: int
    name: str
    is_online: bool = True
    
    # The (x, y) share tuple assigned during the key ceremony.
    share: Optional[Tuple[int, int]] = None

    def go_offline(self):
        """Simulate a controller failure or network disconnect."""
        self.is_online = False

    def go_online(self):
        """Simulate a controller recovering."""
        self.is_online = True

    def assign_share(self, share: Tuple[int, int]):
        """Store the allocated secret share."""
        self.share = share

    def get_share(self) -> Tuple[int, int]:
        """Retrieve the share (fails if offline or no share assigned)."""
        if not self.is_online:
            raise RuntimeError(f"Controller {self.name} is offline!")
        if self.share is None:
            raise RuntimeError(f"Controller {self.name} has no share assigned!")
        return self.share