"""
Trigger simulation scenarios over HTTP for live demos.
"""

import contextlib
import io
from fastapi import APIRouter
from api.schemas import SimulationResponse
from api.system_routes import set_kdc
from simulation.simulation_manager import SimulationManager

router = APIRouter(prefix="/simulation", tags=["Simulation"])


@router.post("/run-all", response_model=SimulationResponse)
def run_all_scenarios():
    """Run all three demonstration scenarios end-to-end."""
    buffer = io.StringIO()
    try:
        sim = SimulationManager()
        with contextlib.redirect_stdout(buffer):
            sim.run_all()
        if sim.kdc.master_key is not None:
            set_kdc(sim.kdc)
        return SimulationResponse(
            scenario="ALL",
            success=True,
            details="All three scenarios completed.",
            logs=buffer.getvalue(),
        )
    except Exception as e:
        return SimulationResponse(
            scenario="ALL",
            success=False,
            details=str(e),
            logs=buffer.getvalue(),
        )