"""
Reconstruction endpoint — the core threshold operation.
"""

from fastapi import APIRouter, HTTPException
from api.schemas import ReconstructRequest, ReconstructResponse
from api.system_routes import get_kdc
from reconstruction.reconstruction_manager import ReconstructionManager

router = APIRouter(prefix="/reconstruction", tags=["Reconstruction"])
recon_manager = ReconstructionManager()


@router.post("/", response_model=ReconstructResponse)
def reconstruct(request: ReconstructRequest):
    """
    Reconstruct the master key using authenticated controller shares.
    Requires at least THRESHOLD (3) valid, online, authenticated controllers.
    """
    kdc = get_kdc()
    try:
        key_bytes = recon_manager.reconstruct_master_key(kdc.controllers, request.tokens)
    except RuntimeError as e:
        raise HTTPException(status_code=400, detail=str(e))

    online_valid = sum(
        1 for c in kdc.controllers
        if c.is_online and c.share is not None and c.controller_id in request.tokens
    )

    return ReconstructResponse(
        status="success",
        key_hex=key_bytes.hex(),
        shares_used=online_valid,
        message="Master key reconstructed successfully."
    )