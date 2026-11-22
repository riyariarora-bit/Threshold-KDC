"""
The KDC Manager orchestrates the initialization and lifecycle
of the master key and the distribution of shares to controllers.
"""

from typing import List
import config

from crypto.shamir import split_secret
from kdc.key_generator import generate_master_key, MasterKey
from controllers.substation import SubstationController


class KDCManager:

    def __init__(self):
        # Master key remains in memory and is never stored in the DB.
        self.master_key: MasterKey | None = None
        self.controllers: List[SubstationController] = []

    def initialize_system(self) -> List[SubstationController]:
        """
        Generates the master key, splits it, and initializes
        the substation controllers with their respective shares.
        """

        if self.master_key is not None:
            raise RuntimeError("KDC system is already initialized")

        # 1. Generate the 256-bit master key.
        master_key = generate_master_key()

        # 2. Split the key using Shamir's Secret Sharing.
        shares = split_secret(
            secret=master_key.as_int,
            n=config.NUM_CONTROLLERS,
            t=config.THRESHOLD,
            p=config.PRIME_P
        )

        if len(shares) != config.NUM_CONTROLLERS:
            raise RuntimeError("Incorrect number of shares generated")

        # 3. Initialize controllers and assign shares.
        controllers = []

        for i, share in enumerate(shares):
            controller = SubstationController(
                controller_id=i + 1,
                name=f"Substation-{chr(65 + i)}"
            )

            controller.assign_share(share)
            controllers.append(controller)

        # 4. Commit initialized state only after successful setup.
        self.master_key = master_key
        self.controllers = controllers

        return self.controllers