"""
Data models representing the database tables.
"""

from dataclasses import dataclass
from typing import Optional

@dataclass
class ControllerModel:
    id: int
    name: str
    status: str
    created_at: str

@dataclass
class KeyMetadataModel:
    version: int
    threshold: int
    total_shares: int
    created_at: str
    status: str

@dataclass
class ShareAssignmentModel:
    id: Optional[int]
    key_version: int
    controller_id: int
    assigned_at: str
    integrity_hash: str

@dataclass
class AuditLogModel:
    id: Optional[int]
    timestamp: str
    event_type: str
    actor: str
    details: dict  # Supabase returns JSONB as a Python dict