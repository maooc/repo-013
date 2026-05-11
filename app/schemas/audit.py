from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel


class AuditLogResponse(BaseModel):
    id: UUID
    action: str
    operator_id: Optional[UUID] = None
    operator_name: Optional[str] = None
    operator_role: Optional[str] = None
    target_type: Optional[str] = None
    target_id: Optional[UUID] = None
    old_status: Optional[str] = None
    new_status: Optional[str] = None
    detail: Optional[str] = None
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True
