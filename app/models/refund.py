import uuid
from datetime import datetime
from decimal import Decimal
from typing import Optional

from sqlalchemy import String, DateTime, Numeric, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class RefundStatus(str):
    PENDING = "pending"
    SUCCESS = "success"
    FAILED = "failed"


class RefundRecord(Base):
    __tablename__ = "refund_records"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    refund_no: Mapped[str] = mapped_column(String(32), unique=True, index=True, nullable=False)
    after_sale_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("after_sale_requests.id"), nullable=False, index=True)
    order_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("orders.id"), nullable=False, index=True)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    
    refund_request_no: Mapped[str] = mapped_column(String(32), unique=True, index=True, nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0.00"), nullable=False)
    status: Mapped[str] = mapped_column(String(20), default=RefundStatus.PENDING, nullable=False)
    
    payment_method: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    payment_trade_no: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    
    operator_id: Mapped[Optional[uuid.UUID]] = mapped_column(ForeignKey("users.id"), nullable=True)
    remark: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    mock_response: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    processed_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    after_sale_request: Mapped["AfterSaleRequest"] = relationship("AfterSaleRequest", back_populates="refund_records")

    def __repr__(self) -> str:
        return f"<RefundRecord {self.refund_no} ({self.status})>"
