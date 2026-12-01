"""FastAPI interface for the educational Threshold KDC prototype.

Run with: uvicorn api:app --reload
Do not expose this demo publicly: it uses in-memory state and has no
authentication, encrypted transport configuration, or secure persistence.
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from threshold_kdc.manager import KDCManager

app = FastAPI(
    title="Threshold KDC API",
    description="Educational 3-of-5 threshold key distribution demonstration.",
    version="0.1.0",
)

# One in-memory manager for this local demo process.
kdc = KDCManager(total_controllers=5, threshold=3)


class RegisterControllerRequest(BaseModel):
    controller_id: str = Field(min_length=1, max_length=64)


class ControllerStatusRequest(BaseModel):
    active: bool


@app.get("/")
def root():
    return {
        "message": "Threshold KDC API is running",
        "threshold": kdc.threshold,
        "total_controllers": kdc.total_controllers,
        "docs": "/docs",
    }


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/controllers/register", status_code=201)
def register_controller(request: RegisterControllerRequest):
    try:
        kdc.register_controller(request.controller_id)
    except (ValueError, TypeError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {"message": "Controller registered", "controller_id": request.controller_id.strip()}


@app.get("/controllers")
def list_controllers():
    return {
        "registered": len(kdc.list_controllers()),
        "required_total": kdc.total_controllers,
        "controllers": kdc.list_controllers(),
    }


@app.patch("/controllers/{controller_id}/status")
def update_controller_status(controller_id: str, request: ControllerStatusRequest):
    try:
        kdc.set_controller_active(controller_id, request.active)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Controller not found") from exc
    except TypeError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {"controller_id": controller_id, "active": request.active}


@app.post("/keys/generate")
def generate_and_distribute():
    try:
        kdc.generate_and_distribute()
    except (ValueError, TypeError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    # Never return the secret or individual shares from this endpoint.
    return {
        "message": "Master secret generated and shares assigned in memory",
        "threshold": kdc.threshold,
        "total_controllers": kdc.total_controllers,
    }


@app.post("/keys/reconstruct")
def reconstruct_key():
    try:
        recovered_secret = kdc.reconstruct_from_active()
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    # Educational endpoint: returns the reconstructed value for demonstration.
    return {
        "message": "Secret reconstructed successfully",
        "recovered_secret": str(recovered_secret),
    }
