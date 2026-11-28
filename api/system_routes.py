"""
System lifecycle endpoints: initialize the KDC, get status.
"""

from fastapi import APIRouter, HTTPException
from api.schemas import InitResponse, ControllerListResponse, ControllerInfo
from kdc.kdc_manager import KDCManager
from storage.key_repository import KeyRepository

router = APIRouter(prefix="/system", tags=["System"])

# Single global KDC instance shared across all endpoints
kdc_instance: KDCManager | None = None


def get_kdc() -> KDCManager:
    if kdc_instance is None:
        raise HTTPException(status_code=400, detail="KDC not initialized. POST /system/init first.")
    return kdc_instance


@router.post("/init", response_model=InitResponse)
def initialize_system():
    """Generate the master key, split it, distribute shares, persist to DB."""
    global kdc_instance
    if kdc_instance is not None and kdc_instance.master_key is not None:
        raise HTTPException(status_code=400, detail="KDC already initialized.")
    kdc_instance = KDCManager()
    controllers = kdc_instance.initialize_system()
    return InitResponse(
        status="success",
        message="KDC initialized and shares distributed.",
        controller_count=len(controllers)
    )


@router.get("/status", response_model=ControllerListResponse)
def get_status():
    """List all controllers and their online/offline status."""
    kdc = get_kdc()
    controllers = kdc.controllers
    infos = [
        ControllerInfo(controller_id=c.controller_id, name=c.name, is_online=c.is_online)
        for c in controllers
    ]
    return ControllerListResponse(
        controllers=infos,
        online_count=sum(1 for c in controllers if c.is_online),
        total=len(controllers)
    )


@router.get("/key-info")
def get_key_info():
    """Read active key metadata from the database (no secret exposed)."""
    key_repo = KeyRepository()
    active = key_repo.get_active_key()
    if active is None:
        raise HTTPException(status_code=404, detail="No active key version.")
    return {
        "version": active.version,
        "threshold": active.threshold,
        "total_shares": active.total_shares,
        "status": active.status,
        "created_at": str(active.created_at),
    }