# """
# Runs full simulation scenarios for the Threshold KDC demonstration.
# """

# import config
# from kdc.kdc_manager import KDCManager
# from reconstruction.reconstruction_manager import ReconstructionManager
# from simulation.failure_simulator import FailureSimulator
# from simulation.tampering_simulator import TamperingSimulator


# class SimulationManager:

#     def __init__(self):
#         self.kdc = KDCManager()
#         self.failure_sim = FailureSimulator()
#         self.tamper_sim = TamperingSimulator()
#         self.recon = ReconstructionManager()

#     @staticmethod
#     def _tokens():
#         return {
#             1: "token-sub-a",
#             2: "token-sub-b",
#             3: "token-sub-c",
#             4: "token-sub-d",
#             5: "token-sub-e",
#         }

#     def run_scenario_failure_resilience(self):
#         """3 controllers survive 2 offline -> reconstruction succeeds."""
#         print("\n" + "=" * 70)
#         print("SCENARIO 1: Failure Resilience (3-of-5 Threshold)")
#         print("=" * 70)

#         controllers = self.kdc.initialize_system()
#         original = self.kdc.master_key.raw_bytes
#         print(f"[+] KDC Initialized. Master key (first 8 bytes): {original[:8].hex()}")

#         # Take controllers 1 and 2 offline
#         self.failure_sim.take_offline(controllers, [1, 2])
#         online = [c for c in controllers if c.is_online]
#         print(f"[+] Controllers 1 and 2 taken OFFLINE.")
#         print(f"[+] Online controllers: {[c.controller_id for c in online]}")

#         # Attempt reconstruction with the remaining 3
#         try:
#             recovered = self.recon.reconstruct_master_key(controllers, self._tokens())
#             print(f"[+] Reconstruction SUCCESS.")
#             print(f"[+] Recovered key (first 8 bytes): {recovered[:8].hex()}")
#             print(f"[+] Keys match: {recovered == original}")
#         except RuntimeError as e:
#             print(f"[-] Reconstruction FAILED: {e}")

#     def run_scenario_threshold_failure(self):
#         """3 controllers offline -> reconstruction is blocked."""
#         print("\n" + "=" * 70)
#         print("SCENARIO 2: Below-Threshold Attack (Only 2 Online)")
#         print("=" * 70)

#         # Reuse the same KDC but take a third controller offline
#         controllers = self.kdc.controllers
#         self.failure_sim.take_offline(controllers, [3])
#         online = [c for c in controllers if c.is_online]
#         print(f"[+] Controller 3 taken OFFLINE.")
#         print(f"[+] Online controllers: {[c.controller_id for c in online]}")

#         try:
#             self.recon.reconstruct_master_key(controllers, self._tokens())
#             print("[-] SECURITY BREACH: Reconstruction should have failed!")
#         except RuntimeError as e:
#             print(f"[+] Reconstruction BLOCKED as expected: {e}")

#     def run_scenario_tampering(self):
#         """1 share tampered -> integrity checker rejects it, 4 valid -> succeeds."""
#         print("\n" + "=" * 70)
#         print("SCENARIO 3: Share Tampering Detection")
#         print("=" * 70)

#         # Reset: bring controllers back online
#         controllers = self.kdc.controllers
#         self.failure_sim.bring_online(controllers, [1, 2, 3])
#         print("[+] All controllers restored to ONLINE.")

#         # Tamper with controller 1
#         original_share = self.tamper_sim.tamper_share(controllers, controller_id=1, new_y=99999)
#         print(f"[!] Controller 1's share TAMPERED: original y={original_share[1]}, new y=99999")

#         try:
#             recovered = self.recon.reconstruct_master_key(controllers, self._tokens())
#             original = self.kdc.master_key.raw_bytes
#             print(f"[+] Reconstruction SUCCEEDED using 4 valid shares (tampered share rejected).")
#             print(f"[+] Keys match: {recovered == original}")
#         except RuntimeError as e:
#             print(f"[-] Reconstruction FAILED: {e}")
#         finally:
#             self.tamper_sim.restore_share(controllers, 1, original_share)

#     def run_all(self):
#         self.run_scenario_failure_resilience()
#         self.run_scenario_threshold_failure()
#         self.run_scenario_tampering()
#         print("\n" + "=" * 70)
#         print("SIMULATION COMPLETE")
#         print("=" * 70)

"""
Runs full simulation scenarios for the Threshold KDC demonstration.
"""

from kdc.kdc_manager import KDCManager
from reconstruction.reconstruction_manager import ReconstructionManager
from simulation.failure_simulator import FailureSimulator
from simulation.tampering_simulator import TamperingSimulator


class SimulationManager:

    def __init__(self):
        self.kdc = KDCManager()
        self.failure_sim = FailureSimulator()
        self.tamper_sim = TamperingSimulator()
        self.recon = ReconstructionManager()

    @staticmethod
    def _tokens():
        return {
            1: "token-sub-a",
            2: "token-sub-b",
            3: "token-sub-c",
            4: "token-sub-d",
            5: "token-sub-e",
        }

    def run_scenario_failure_resilience(self):
        """3 controllers survive 2 offline -> reconstruction succeeds."""

        print("\n" + "=" * 70)
        print("SCENARIO 1: Failure Resilience (3-of-5 Threshold)")
        print("=" * 70)

        controllers = self.kdc.initialize_system()
        original = self.kdc.master_key.raw_bytes

        print("[+] KDC Initialized successfully.")

        # Take controllers 1 and 2 offline.
        self.failure_sim.take_offline(controllers, [1, 2])

        online = [c for c in controllers if c.is_online]

        print("[+] Controllers 1 and 2 taken OFFLINE.")
        print(f"[+] Online controllers: {[c.controller_id for c in online]}")

        # Attempt reconstruction with the remaining 3 controllers.
        try:
            recovered = self.recon.reconstruct_master_key(
                controllers, self._tokens()
            )

            print("[+] Reconstruction SUCCESS.")
            print(f"[+] Keys match: {recovered == original}")

        except RuntimeError as e:
            print(f"[-] Reconstruction FAILED: {e}")

    def run_scenario_threshold_failure(self):
        """3 controllers offline -> reconstruction is blocked."""

        print("\n" + "=" * 70)
        print("SCENARIO 2: Below-Threshold Attack (Only 2 Online)")
        print("=" * 70)

        # Reuse the same KDC but take a third controller offline.
        controllers = self.kdc.controllers

        self.failure_sim.take_offline(controllers, [3])

        online = [c for c in controllers if c.is_online]

        print("[+] Controller 3 taken OFFLINE.")
        print(f"[+] Online controllers: {[c.controller_id for c in online]}")

        try:
            self.recon.reconstruct_master_key(
                controllers, self._tokens()
            )

            print("[-] SECURITY BREACH: Reconstruction should have failed!")

        except RuntimeError as e:
            print(f"[+] Reconstruction BLOCKED as expected: {e}")

    def run_scenario_tampering(self):
        """1 share tampered -> integrity checker rejects it, 4 valid -> succeeds."""

        print("\n" + "=" * 70)
        print("SCENARIO 3: Share Tampering Detection")
        print("=" * 70)

        # Bring controllers back online.
        controllers = self.kdc.controllers

        self.failure_sim.bring_online(controllers, [1, 2, 3])

        print("[+] All controllers restored to ONLINE.")

        # Tamper with controller 1's share.
        original_share = self.tamper_sim.tamper_share(
            controllers,
            controller_id=1,
            new_y=99999
        )

        print(
            f"[!] Controller 1's share TAMPERED: "
            f"original y={original_share[1]}, new y=99999"
        )

        try:
            recovered = self.recon.reconstruct_master_key(
                controllers, self._tokens()
            )

            original = self.kdc.master_key.raw_bytes

            print(
                "[+] Reconstruction SUCCEEDED using 4 valid shares "
                "(tampered share rejected)."
            )
            print(f"[+] Keys match: {recovered == original}")

        except RuntimeError as e:
            print(f"[-] Reconstruction FAILED: {e}")

        finally:
            # Restore the original share after the simulation.
            self.tamper_sim.restore_share(
                controllers, 1, original_share
            )

    def run_all(self):
        """Runs all three demonstration scenarios."""

        self.run_scenario_failure_resilience()
        self.run_scenario_threshold_failure()
        self.run_scenario_tampering()

        print("\n" + "=" * 70)
        print("SIMULATION COMPLETE")
        print("=" * 70)
