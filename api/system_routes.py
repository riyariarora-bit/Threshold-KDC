"""
System lifecycle endpoints: initialize the KDC, get status.
"""

from fastapi import APIRouter, HTTPException
from api.schemas import InitResponse, ControllerListResponse, ControllerInfo, AuditLogItem
from kdc.kdc_manager import KDCManager
from security.access_control import access_control
from storage.audit_repository import AuditRepository
from storage.key_repository import KeyRepository

router = APIRouter(prefix="/system", tags=["System"])

# Single global KDC instance shared across all endpoints
kdc_instance: KDCManager | None = None
tampered_shares: dict[int, tuple[int, int]] = {}


def get_kdc() -> KDCManager:
    if kdc_instance is None:
        raise HTTPException(status_code=400, detail="KDC not initialized. POST /system/init first.")
    return kdc_instance


def set_kdc(kdc: KDCManager) -> None:
    """Update the shared global KDC instance (e.g., after running simulations)."""
    global kdc_instance
    kdc_instance = kdc
    tampered_shares.clear()
    access_control.maintenance_mode = False
    access_control.failed_attempts.clear()


@router.post("/init", response_model=InitResponse)
def initialize_system():
    """Generate the master key, split it, distribute shares, persist to DB."""
    global kdc_instance
    if kdc_instance is not None and kdc_instance.master_key is not None:
        raise HTTPException(status_code=400, detail="KDC already initialized.")
    new_kdc = KDCManager()
    try:
        controllers = new_kdc.initialize_system()
    except (RuntimeError, ValueError) as e:
        raise HTTPException(status_code=400, detail=str(e))
    set_kdc(new_kdc)
    return InitResponse(
        status="success",
        message="KDC initialized and shares distributed.",
        controller_count=len(controllers)
    )


@router.post("/rotate", response_model=InitResponse)
def rotate_master_key():
    """Rotate to a fresh master key version and redistribute shares."""
    new_kdc = KDCManager()
    try:
        controllers = new_kdc.initialize_system()
    except (RuntimeError, ValueError) as e:
        raise HTTPException(status_code=400, detail=str(e))
    set_kdc(new_kdc)
    return InitResponse(
        status="success",
        message="Master key rotated and new shares distributed.",
        controller_count=len(controllers)
    )


@router.get("/status", response_model=ControllerListResponse)
def get_status():
    """List all controllers and their online/offline status."""
    kdc = get_kdc()
    controllers = kdc.controllers
    infos = [
        ControllerInfo(
            controller_id=c.controller_id,
            name=c.name,
            is_online=c.is_online,
            is_tampered=(c.controller_id in tampered_shares),
        )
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


@router.get("/audit-logs", response_model=list[AuditLogItem])
def get_audit_logs(limit: int = 30):
    """Fetch recent immutable audit log events from the database."""
    repo = AuditRepository()
    logs = repo.get_all_logs()
    bounded = logs[: max(1, min(limit, 100))]
    return [
        AuditLogItem(
            id=log.id,
            timestamp=str(log.timestamp),
            event_type=log.event_type,
            actor=log.actor,
            details=log.details or {},
        )
        for log in bounded
    ]