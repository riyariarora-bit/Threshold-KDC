"""
Global access control and rate limiting.
"""


class AccessControl:
    MAX_FAILED_ATTEMPTS = 3

    def __init__(self):
        self.maintenance_mode = False
        self.failed_attempts = {}

    @staticmethod
    def _validate_controller_id(controller_id: int):
        if type(controller_id) is not int or controller_id <= 0:
            raise ValueError("Invalid controller ID")

    def set_maintenance_mode(self, status: bool):
        """Enables or disables global maintenance mode."""
        if not isinstance(status, bool):
            raise TypeError("Maintenance status must be a boolean")

        self.maintenance_mode = status

    def is_system_accessible(self) -> bool:
        """Checks whether the system accepts requests."""
        return not self.maintenance_mode

    def record_failed_attempt(self, controller_id: int):
        """Records a failed authentication attempt."""
        self._validate_controller_id(controller_id)

        self.failed_attempts[controller_id] = (
            self.failed_attempts.get(controller_id, 0) + 1
        )

    def is_locked_out(self, controller_id: int) -> bool:
        """Checks whether a controller has been locked out."""
        self._validate_controller_id(controller_id)

        return (
            self.failed_attempts.get(controller_id, 0)
            >= self.MAX_FAILED_ATTEMPTS
        )

    def reset_attempts(self, controller_id: int):
        """Resets failed attempts after successful authentication."""
        self._validate_controller_id(controller_id)
        self.failed_attempts.pop(controller_id, None)


# Global instance
access_control = AccessControl()