"""
Validates inputs before they are processed by the database or crypto engine.
"""

import config


class InputValidator:

    @staticmethod
    def validate_controller_id(controller_id: int) -> bool:
        """Validates controller ID against microgrid bounds."""
        if type(controller_id) is not int:
            raise TypeError("Controller ID must be an integer")

        if not 1 <= controller_id <= config.NUM_CONTROLLERS:
            raise ValueError(
                f"Controller ID must be between 1 and {config.NUM_CONTROLLERS}"
            )

        return True

    @staticmethod
    def validate_threshold(threshold: int) -> bool:
        """Validates the Shamir secret-sharing threshold."""
        if type(threshold) is not int:
            raise TypeError("Threshold must be an integer")

        if not 2 <= threshold <= config.NUM_CONTROLLERS:
            raise ValueError(
                f"Threshold must be between 2 and {config.NUM_CONTROLLERS}"
            )

        return True

    @staticmethod
    def validate_share(share: tuple) -> bool:
        """Validates a Shamir share (x, y)."""
        if not isinstance(share, tuple) or len(share) != 2:
            raise TypeError("Share must be a tuple of (x, y)")

        x, y = share

        InputValidator.validate_controller_id(x)

        if type(y) is not int:
            raise TypeError("Share y-coordinate must be an integer")

        if not 0 <= y < config.PRIME_P:
            raise ValueError(
                f"Share y-coordinate must be in the field "
                f"[0, {config.PRIME_P - 1}]"
            )

        return True

    @staticmethod
    def validate_token(token: str) -> bool:
        """Validates an authentication token."""
        if not isinstance(token, str):
            raise TypeError("Token must be a string")

        if not token.strip():
            raise ValueError("Token cannot be empty")

        if len(token) > 512:
            raise ValueError("Token exceeds maximum allowed length")

        return True