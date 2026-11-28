"""
FastAPI entry point for the Threshold KDC.
Run with: uvicorn api.main:app --reload
"""

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from api.system_routes import router as system_router
from api.controller_routes import router as controller_router
from api.reconstruction_routes import router as reconstruction_router
from api.simulation_routes import router as simulation_router

app = FastAPI(
    title="Threshold KDC — Microgrid Key Management",
    description="3-of-5 Shamir Secret Sharing with EEA-based Reconstruction",
    version="1.0.0",
)

app.include_router(system_router)
app.include_router(controller_router)
app.include_router(reconstruction_router)
app.include_router(simulation_router)


@app.get("/")
def root():
    return {
        "service": "Threshold KDC",
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health")
def health():
    return {"status": "ok"}