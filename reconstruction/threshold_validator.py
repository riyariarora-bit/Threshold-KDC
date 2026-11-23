"""
Validates if enough valid, distinct shares are present
to meet the Shamir reconstruction threshold.
"""

from typing import List, Tuple
import config

Share = Tuple[int, int]

class ThresholdValidator:

    @staticmethod
    def has_enough_shares(shares: List[Share]) -> bool:
        """
        Checks whether enough distinct and valid shares
        are available for reconstruction.
        """
        if not isinstance(shares, list):
            raise TypeError("Shares must be provided as a list")

        valid_x_coordinates = set()

        for share in shares:
            # Check share structure.
            if not isinstance(share, tuple) or len(share) != 2:
                continue

            x, y = share

            # Check coordinate types (strict int check to exclude booleans).
            if type(x) is not int or type(y) is not int:
                continue

            # Check valid controller coordinates.
            if not 1 <= x <= config.NUM_CONTROLLERS:
                continue

            # Check field boundaries.
            if not 0 <= y < config.PRIME_P:
                continue

            valid_x_coordinates.add(x)

        return len(valid_x_coordinates) >= config.THRESHOLD