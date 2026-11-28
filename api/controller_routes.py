"""
Controller management endpoints.
"""

from fastapi import APIRouter, HTTPException
from api.schemas import ControllerActionResponse
from api.system_routes import get_kdc
from simulation.failure_simulator import FailureSimulator

router = APIRouter(prefix="/controllers", tags=["Controllers"])
failure_sim = FailureSimulator()


@router.post("/{controller_id}/offline", response_model=ControllerActionResponse)
def take_offline(controller_id: int):
    """Simulate a substation going offline."""
    if not 1 <= controller_id <= 5:
        raise HTTPException(status_code=400, detail="Controller ID must be 1-5.")
    kdc = get_kdc()
    affected = failure_sim.take_offline(kdc.controllers, [controller_id])
    if not affected:
        raise HTTPException(status_code=409, detail=f"Controller {controller_id} is already offline.")
    return ControllerActionResponse(
        status="success", controller_id=controller_id, is_online=False
    )


@router.post("/{controller_id}/online", response_model=ControllerActionResponse)
def bring_online(controller_id: int):
    """Bring a substation back online."""
    if not 1 <= controller_id <= 5:
        raise HTTPException(status_code=400, detail="Controller ID must be 1-5.")
    kdc = get_kdc()
    affected = failure_sim.bring_online(kdc.controllers, [controller_id])
    if not affected:
        raise HTTPException(status_code=409, detail=f"Controller {controller_id} is already online.")
    return ControllerActionResponse(
        status="success", controller_id=controller_id, is_online=True
    )