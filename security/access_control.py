"""
Global access control and rate limiting.
"""

class AccessControl:
    def __init__(self):
        self.maintenance_mode = False
        self.failed_attempts = {} # Maps controller_id to fail count
        self.MAX_FAILED_ATTEMPTS = 3

    def set_maintenance_mode(self, status: bool):
        """Enables or disables global maintenance mode."""
        self.maintenance_mode = status

    def is_system_accessible(self) -> bool:
        """Checks if the system is currently accepting requests."""
        return not self.maintenance_mode

    def record_failed_attempt(self, controller_id: int):
        """Logs a failed authentication attempt."""
        self.failed_attempts[controller_id] = self.failed_attempts.get(controller_id, 0) + 1

    def is_locked_out(self, controller_id: int) -> bool:
        """Checks if a controller has been locked out due to too many failures."""
        return self.failed_attempts.get(controller_id, 0) >= self.MAX_FAILED_ATTEMPTS

    def reset_attempts(self, controller_id: int):
        """Resets the failure count upon successful authentication."""
        if controller_id in self.failed_attempts:
            del self.failed_attempts[controller_id]

# Global instance to be used across the application
access_control = AccessControl()