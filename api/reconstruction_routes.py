"""
Reconstruction endpoint — the core threshold operation.
"""

from fastapi import APIRouter, HTTPException
from api.schemas import ReconstructRequest, ReconstructResponse
from api.system_routes import get_kdc
from reconstruction.reconstruction_manager import ReconstructionManager

router = APIRouter(prefix="/reconstruction", tags=["Reconstruction"])
_recon_manager: ReconstructionManager | None = None


def _get_recon_manager() -> ReconstructionManager:
    global _recon_manager
    if _recon_manager is None:
        _recon_manager = ReconstructionManager()
    return _recon_manager


@router.post("/", response_model=ReconstructResponse)
def reconstruct(request: ReconstructRequest):
    """
    Reconstruct the master key using authenticated controller shares.
    Requires at least THRESHOLD (3) valid, online, authenticated controllers.
    """
    kdc = get_kdc()
    try:
        key_bytes, shares_used = _get_recon_manager().reconstruct_master_key_with_count(
            kdc.controllers, request.tokens
        )
    except (RuntimeError, ValueError, TypeError) as e:
        raise HTTPException(status_code=400, detail=str(e))

    return ReconstructResponse(
        status="success",
        key_hex=key_bytes.hex(),
        shares_used=shares_used,
        message="Master key reconstructed successfully."
    )