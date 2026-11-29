"""
FastAPI entry point for the Threshold KDC.
Run with: uvicorn api.main:app --reload
"""

from pathlib import Path
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from api.system_routes import router as system_router
from api.controller_routes import router as controller_router
from api.reconstruction_routes import router as reconstruction_router
from api.simulation_routes import router as simulation_router

FRONTEND_DIR = Path(__file__).resolve().parents[1] / "frontend"

app = FastAPI(
    title="Threshold KDC — Microgrid Key Management",
    description="3-of-5 Shamir Secret Sharing with EEA-based Reconstruction",
    version="1.0.0",
)

app.include_router(system_router)
app.include_router(controller_router)
app.include_router(reconstruction_router)
app.include_router(simulation_router)

if FRONTEND_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")


@app.get("/", include_in_schema=False)
def root():
    index_path = FRONTEND_DIR / "index.html"
    if index_path.exists():
        return FileResponse(index_path)
    return {
        "service": "Threshold KDC",
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/api-info")
def api_info():
    return {
        "service": "Threshold KDC",
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health")
def health():
    return {"status": "ok"}