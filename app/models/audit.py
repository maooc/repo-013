import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import String, DateTime, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class AuditAction(str):
    LOGIN = "login"
    CREATE_ORDER = "create_order"
    CREATE_AFTER_SALE = "create_after_sale"
    CS_APPROVE = "cs_approve"
    CS_REJECT = "cs_reject"
    WAREHOUSE_RECEIVE = "warehouse_receive"
    WAREHOUSE_REJECT = "warehouse_reject"
    EXECUTE_REFUND = "execute_refund"
    STATUS_CHANGE = "status_change"


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    action: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    
    operator_id: Mapped[Optional[uuid.UUID]] = mapped_column(ForeignKey("users.id"), nullable=True, index=True)
    operator_name: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    operator_role: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    
    target_type: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    target_id: Mapped[Optional[uuid.UUID]] = mapped_column(nullable=True, index=True)
    
    old_status: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    new_status: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    
    detail: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    ip_address: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    user_agent: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)

    def __repr__(self) -> str:
        return f"<AuditLog {self.action} by {self.operator_name}>"
