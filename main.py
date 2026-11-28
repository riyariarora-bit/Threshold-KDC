"""
Threshold KDC — Main Entry Point

Runs the full simulation demonstration showing:
  1. Failure resilience (3-of-5 threshold)
  2. Threshold enforcement (below-threshold rejection)
  3. Share tampering detection and recovery
"""

from simulation.simulation_manager import SimulationManager


def main():
    print("\n" + "#" * 70)
    print("# THRESHOLD KDC SIMULATION — Microgrid Key Management")
    print("# 3-of-5 Shamir Secret Sharing with EEA-based Reconstruction")
    print("#" * 70)

    simulation = SimulationManager()
    simulation.run_all()


if __name__ == "__main__":
    main()