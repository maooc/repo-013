from datetime import datetime
from decimal import Decimal
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel


class OrderItemBase(BaseModel):
    product_id: UUID
    product_name: str
    product_sku: Optional[str] = None
    quantity: int = 1
    unit_price: Decimal
    size: Optional[str] = None
    color: Optional[str] = None


class OrderItemCreate(OrderItemBase):
    pass


class OrderItemResponse(OrderItemBase):
    id: UUID
    order_id: UUID
    total_amount: Decimal
    created_at: datetime

    class Config:
        from_attributes = True


class OrderBase(BaseModel):
    shipping_address: Optional[str] = None
    remark: Optional[str] = None


class OrderCreate(OrderBase):
    items: List[OrderItemCreate]


class OrderResponse(OrderBase):
    id: UUID
    order_no: str
    user_id: UUID
    status: str
    total_amount: Decimal
    paid_amount: Decimal
    refunded_amount: Decimal
    refundable_amount: Decimal
    paid_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    items: List[OrderItemResponse]

    class Config:
        from_attributes = True
