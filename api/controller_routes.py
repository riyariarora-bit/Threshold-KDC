"""
Controller management endpoints.
"""

from fastapi import APIRouter, HTTPException
import config
from api.schemas import ControllerActionResponse, TamperRequest, TamperResponse
from api.system_routes import get_kdc, tampered_shares
from security.access_control import access_control
from simulation.failure_simulator import FailureSimulator
from simulation.tampering_simulator import TamperingSimulator

router = APIRouter(prefix="/controllers", tags=["Controllers"])
_failure_sim: FailureSimulator | None = None
_tamper_sim: TamperingSimulator | None = None


def _get_failure_sim() -> FailureSimulator:
    global _failure_sim
    if _failure_sim is None:
        _failure_sim = FailureSimulator()
    return _failure_sim


def _get_tamper_sim() -> TamperingSimulator:
    global _tamper_sim
    if _tamper_sim is None:
        _tamper_sim = TamperingSimulator()
    return _tamper_sim


def _validate_and_find_controller(controller_id: int):
    if not 1 <= controller_id <= config.NUM_CONTROLLERS:
        raise HTTPException(
            status_code=400,
            detail=f"Controller ID must be 1-{config.NUM_CONTROLLERS}.",
        )
    kdc = get_kdc()
    if not any(c.controller_id == controller_id for c in kdc.controllers):
        raise HTTPException(status_code=404, detail=f"Controller {controller_id} not found.")
    return kdc


@router.post("/{controller_id}/offline", response_model=ControllerActionResponse)
def take_offline(controller_id: int):
    """Simulate a substation going offline."""
    kdc = _validate_and_find_controller(controller_id)
    affected = _get_failure_sim().take_offline(kdc.controllers, [controller_id])
    if not affected:
        raise HTTPException(status_code=409, detail=f"Controller {controller_id} is already offline.")
    return ControllerActionResponse(
        status="success", controller_id=controller_id, is_online=False
    )


@router.post("/{controller_id}/online", response_model=ControllerActionResponse)
def bring_online(controller_id: int):
    """Bring a substation back online."""
    kdc = _validate_and_find_controller(controller_id)
    affected = _get_failure_sim().bring_online(kdc.controllers, [controller_id])
    if not affected:
        raise HTTPException(status_code=409, detail=f"Controller {controller_id} is already online.")
    return ControllerActionResponse(
        status="success", controller_id=controller_id, is_online=True
    )


@router.post("/{controller_id}/tamper", response_model=TamperResponse)
def tamper_controller_share(controller_id: int, body: TamperRequest | None = None):
    """Simulate tampering with a controller's in-memory share."""
    kdc = _validate_and_find_controller(controller_id)
    if controller_id in tampered_shares:
        raise HTTPException(status_code=409, detail=f"Controller {controller_id} share is already tampered.")
    new_y = body.new_y if body is not None else 99999
    try:
        original = _get_tamper_sim().tamper_share(kdc.controllers, controller_id, new_y)
    except (RuntimeError, ValueError) as e:
        raise HTTPException(status_code=400, detail=str(e))
    tampered_shares[controller_id] = original
    return TamperResponse(
        status="success",
        controller_id=controller_id,
        is_tampered=True,
        message=f"Controller {controller_id} share tampered (y replaced with {new_y}).",
    )


@router.post("/{controller_id}/restore", response_model=TamperResponse)
def restore_controller_share(controller_id: int):
    """Restore a previously tampered share."""
    kdc = _validate_and_find_controller(controller_id)
    original = tampered_shares.get(controller_id)
    if original is None:
        raise HTTPException(status_code=409, detail=f"Controller {controller_id} share is not tampered.")
    _get_tamper_sim().restore_share(kdc.controllers, controller_id, original)
    del tampered_shares[controller_id]
    return TamperResponse(
        status="success",
        controller_id=controller_id,
        is_tampered=False,
        message=f"Controller {controller_id} original share restored.",
    )


@router.post("/{controller_id}/unlock")
def unlock_controller(controller_id: int):
    """Reset failed authentication attempts and clear lockout for a controller."""
    _validate_and_find_controller(controller_id)
    access_control.reset_attempts(controller_id)
    return {
        "status": "success",
        "controller_id": controller_id,
        "is_locked_out": False,
        "message": f"Controller {controller_id} failed attempts cleared.",
    }