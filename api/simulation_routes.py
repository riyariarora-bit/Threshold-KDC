"""
Trigger simulation scenarios over HTTP for live demos.
"""

from fastapi import APIRouter
from api.schemas import SimulationResponse
from simulation.simulation_manager import SimulationManager

router = APIRouter(prefix="/simulation", tags=["Simulation"])


@router.post("/run-all", response_model=SimulationResponse)
def run_all_scenarios():
    """Run all three demonstration scenarios end-to-end."""
    try:
        SimulationManager().run_all()
        return SimulationResponse(
            scenario="ALL",
            success=True,
            details="All three scenarios completed. See server logs for full output."
        )
    except Exception as e:
        return SimulationResponse(
            scenario="ALL",
            success=False,
            details=str(e)
        )