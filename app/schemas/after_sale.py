from datetime import datetime
from decimal import Decimal
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel


class AfterSaleCreate(BaseModel):
    order_id: UUID
    refund_amount: Decimal
    reason: str
    description: Optional[str] = None
    evidence_images: Optional[str] = None
    return_tracking_no: Optional[str] = None
    return_company: Optional[str] = None


class AfterSaleReview(BaseModel):
    remark: Optional[str] = None
    return_tracking_no: Optional[str] = None
    return_company: Optional[str] = None


class WarehouseReview(BaseModel):
    remark: Optional[str] = None


class RefundRequest(BaseModel):
    refund_request_no: str
    remark: Optional[str] = None


class AfterSaleResponse(BaseModel):
    id: UUID
    request_no: str
    order_id: UUID
    user_id: UUID
    type: str
    status: str
    refund_amount: Decimal
    reason: str
    description: Optional[str] = None
    evidence_images: Optional[str] = None
    return_tracking_no: Optional[str] = None
    return_company: Optional[str] = None
    cs_operator_id: Optional[UUID] = None
    cs_remark: Optional[str] = None
    warehouse_operator_id: Optional[UUID] = None
    warehouse_remark: Optional[str] = None
    refund_request_no: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class RefundRecordResponse(BaseModel):
    id: UUID
    refund_no: str
    after_sale_id: UUID
    order_id: UUID
    user_id: UUID
    refund_request_no: str
    amount: Decimal
    status: str
    payment_method: Optional[str] = None
    payment_trade_no: Optional[str] = None
    operator_id: Optional[UUID] = None
    remark: Optional[str] = None
    processed_at: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True
