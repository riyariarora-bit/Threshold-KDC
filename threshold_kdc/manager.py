"""In-memory KDC coordinator for the educational threshold-sharing demo.

This module is a learning prototype, not a production key-management service.
"""
from dataclasses import dataclass
import secrets
from .field import PrimeField
from .shamir import split_secret
from .reconstruct import reconstruct_secret


@dataclass
class Controller:
    controller_id: str
    active: bool = True
    share: tuple[int, int] | None = None


class KDCManager:
    """Manage controller registration and distribute threshold shares in memory."""

    def __init__(self, total_controllers: int = 5, threshold: int = 3,
                 prime: int = 2**127 - 1):
        PrimeField(prime)  # Validate the field modulus at construction.
        if type(total_controllers) is not int or type(threshold) is not int:
            raise TypeError("Controller count and threshold must be integers")
        if not 2 <= threshold <= total_controllers < prime:
            raise ValueError("Require 2 <= threshold <= total_controllers < prime")
        self.total_controllers = total_controllers
        self.threshold = threshold
        self.prime = prime
        self._controllers: dict[str, Controller] = {}
        self._secret: int | None = None

    def register_controller(self, controller_id: str) -> None:
        if not isinstance(controller_id, str) or not controller_id.strip():
            raise ValueError("Controller ID must be a non-empty string")
        controller_id = controller_id.strip()
        if controller_id in self._controllers:
            raise ValueError("Controller is already registered")
        if len(self._controllers) >= self.total_controllers:
            raise ValueError("Maximum controller capacity reached")
        self._controllers[controller_id] = Controller(controller_id)

    def list_controllers(self) -> list[dict]:
        return [
            {"controller_id": item.controller_id,
             "active": item.active,
             "has_share": item.share is not None}
            for item in self._controllers.values()
        ]

    def set_controller_active(self, controller_id: str, active: bool) -> None:
        if controller_id not in self._controllers:
            raise KeyError("Unknown controller")
        if type(active) is not bool:
            raise TypeError("active must be a boolean")
        self._controllers[controller_id].active = active

    def generate_and_distribute(self, secret: int | None = None) -> None:
        """Generate (or accept for testing) a field element and assign one share per controller."""
        if len(self._controllers) != self.total_controllers:
            raise ValueError(f"Register exactly {self.total_controllers} controllers first")
        if secret is None:
            secret = secrets.randbelow(self.prime)
        if type(secret) is not int or not 0 <= secret < self.prime:
            raise ValueError("Secret must be an integer in the configured field")
        shares = split_secret(secret, self.total_controllers, self.threshold, self.prime)
        self._secret = secret
        for controller, share in zip(self._controllers.values(), shares):
            controller.share = share

    def reconstruct_from_active(self) -> int:
        available = [controller.share for controller in self._controllers.values()
                     if controller.active and controller.share is not None]
        if len(available) < self.threshold:
            raise ValueError(
                f"Not enough active shares: need {self.threshold}, have {len(available)}"
            )
        return reconstruct_secret(available[:self.threshold], self.threshold, self.prime)
