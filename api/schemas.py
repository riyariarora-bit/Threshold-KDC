"""
Pydantic schemas for the API layer.
All input validation happens here before hitting the KDC.
"""

from pydantic import BaseModel, Field
from typing import Dict, List


class InitResponse(BaseModel):
    status: str
    message: str
    controller_count: int


class ControllerInfo(BaseModel):
    controller_id: int
    name: str
    is_online: bool
    is_tampered: bool = False


class ControllerListResponse(BaseModel):
    controllers: List[ControllerInfo]
    online_count: int
    total: int


class ControllerActionResponse(BaseModel):
    status: str
    controller_id: int
    is_online: bool


class TamperRequest(BaseModel):
    new_y: int = Field(default=99999, description="Tampered y-coordinate value")


class TamperResponse(BaseModel):
    status: str
    controller_id: int
    is_tampered: bool
    message: str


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
    logs: str = ""


class AuditLogItem(BaseModel):
    id: int | None = None
    timestamp: str
    event_type: str
    actor: str
    details: dict