"""
Validates inputs before they are processed by the database or crypto engine.
"""

import config

class InputValidator:
    @staticmethod
    def validate_controller_id(controller_id: int) -> bool:
        """Ensures the controller ID is an integer within the microgrid bounds (1-5)."""
        if not isinstance(controller_id, int) or isinstance(controller_id, bool):
            raise TypeError("Controller ID must be an integer")
        if not (1 <= controller_id <= config.NUM_CONTROLLERS):
            raise ValueError(f"Controller ID must be between 1 and {config.NUM_CONTROLLERS}")
        return True

    @staticmethod
    def validate_threshold(threshold: int) -> bool:
        """Ensures the threshold is valid for the Shamir scheme (>= 2)."""
        if not isinstance(threshold, int) or isinstance(threshold, bool):
            raise TypeError("Threshold must be an integer")
        if threshold < 2:
            raise ValueError("Threshold must be at least 2")
        return True

    @staticmethod
    def validate_share(share: tuple) -> bool:
        """
        Ensures a share is a valid tuple of two integers (x, y).
        The x-coordinate must be a valid controller ID.
        The y-coordinate must be within the finite field.
        """
        if not isinstance(share, tuple) or len(share) != 2:
            raise TypeError("Share must be a tuple of (x, y)")
            
        x, y = share
        
        # Validate x
        InputValidator.validate_controller_id(x)
        
        # Validate y
        if not isinstance(y, int) or isinstance(y, bool):
            raise TypeError("Share y-coordinate must be an integer")
        if not (0 <= y < config.PRIME_P):
            raise ValueError(f"Share y-coordinate must be in the field [0, {config.PRIME_P - 1}]")
            
        return True

    @staticmethod
    def validate_token(token: str) -> bool:
        """Ensures the authentication token is a non-empty string."""
        if not isinstance(token, str):
            raise TypeError("Token must be a string")
        if not token.strip():
            raise ValueError("Token cannot be empty")
        return True