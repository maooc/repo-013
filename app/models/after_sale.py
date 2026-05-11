import uuid
from datetime import datetime
from decimal import Decimal
from typing import List, Optional

from sqlalchemy import String, DateTime, Numeric, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class AfterSaleStatus(str):
    REQUESTED = "requested"
    APPROVED = "approved"
    REJECTED = "rejected"
    WAITING_RETURN = "waiting_return"
    RECEIVED = "received"
    REFUNDED = "refunded"
    CLOSED = "closed"


class AfterSaleType(str):
    RETURN_REFUND = "return_refund"


class AfterSaleRequest(Base):
    __tablename__ = "after_sale_requests"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    request_no: Mapped[str] = mapped_column(String(32), unique=True, index=True, nullable=False)
    order_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("orders.id"), nullable=False, index=True)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    type: Mapped[str] = mapped_column(String(20), default=AfterSaleType.RETURN_REFUND, nullable=False)
    status: Mapped[str] = mapped_column(String(20), default=AfterSaleStatus.REQUESTED, nullable=False)
    
    refund_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0.00"), nullable=False)
    reason: Mapped[str] = mapped_column(String(500), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    evidence_images: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    return_tracking_no: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    return_company: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    
    cs_operator_id: Mapped[Optional[uuid.UUID]] = mapped_column(ForeignKey("users.id"), nullable=True)
    cs_remark: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    warehouse_operator_id: Mapped[Optional[uuid.UUID]] = mapped_column(ForeignKey("users.id"), nullable=True)
    warehouse_remark: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    refund_request_no: Mapped[Optional[str]] = mapped_column(String(32), unique=True, nullable=True)
    
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    order: Mapped["Order"] = relationship("Order", back_populates="after_sale_requests")
    refund_records: Mapped[List["RefundRecord"]] = relationship(
        "RefundRecord", back_populates="after_sale_request", lazy="selectin"
    )

    def __repr__(self) -> str:
        return f"<AfterSaleRequest {self.request_no} ({self.status})>"
