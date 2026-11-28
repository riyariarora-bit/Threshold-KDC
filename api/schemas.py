"""
Pydantic schemas for the API layer.
All input validation happens here before hitting the KDC.
"""

from pydantic import BaseModel, Field
from typing import Dict, List, Optional


class InitResponse(BaseModel):
    status: str
    message: str
    controller_count: int


class ControllerInfo(BaseModel):
    controller_id: int
    name: str
    is_online: bool


class ControllerListResponse(BaseModel):
    controllers: List[ControllerInfo]
    online_count: int
    total: int


class ControllerActionResponse(BaseModel):
    status: str
    controller_id: int
    is_online: bool


class ReconstructRequest(BaseModel):
    tokens: Dict[int, str] = Field(
        ...,
        description="Mapping of controller_id -> authentication token"
    )


class ReconstructResponse(BaseModel):
    status: str
    key_hex: str
    shares_used: int
    message: str


class SimulationResponse(BaseModel):
    scenario: str
    success: bool
    details: str