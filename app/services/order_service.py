from datetime import datetime
from decimal import Decimal
from typing import List, Optional
from uuid import UUID, uuid4

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.order import Order, OrderItem, OrderStatus
from app.models.user import User


class OrderService:
    def __init__(self, db: AsyncSession):
        self.db = db

    def _generate_order_no(self) -> str:
        import time
        timestamp = int(time.time() * 1000)
        random_suffix = uuid4().hex[:6].upper()
        return f"ORD{timestamp}{random_suffix}"

    async def get_by_id(self, order_id: UUID, user_id: Optional[UUID] = None) -> Optional[Order]:
        query = select(Order).options(selectinload(Order.items)).where(Order.id == order_id)
        if user_id:
            query = query.where(Order.user_id == user_id)
        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def list_by_user(
        self,
        user_id: UUID,
        status: Optional[str] = None,
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[Order], int]:
        query = select(Order).options(selectinload(Order.items)).where(Order.user_id == user_id)
        
        if status:
            query = query.where(Order.status == status)
        
        count_query = select(func.count()).select_from(query.subquery())
        count_result = await self.db.execute(count_query)
        total = count_result.scalar() or 0
        
        query = query.order_by(Order.created_at.desc())
        query = query.offset((page - 1) * page_size).limit(page_size)
        
        result = await self.db.execute(query)
        orders = result.scalars().unique().all()
        
        return list(orders), total

    async def create_sample_order(self, user_id: UUID) -> Order:
        order_no = self._generate_order_no()
        product_id = uuid4()
        
        total_amount = Decimal("599.00")
        paid_amount = total_amount
        
        order = Order(
            order_no=order_no,
            user_id=user_id,
            status=OrderStatus.PAID,
            total_amount=total_amount,
            paid_amount=paid_amount,
            refunded_amount=Decimal("0.00"),
            shipping_address="北京市朝阳区某某街道123号 张三 13800138000",
            paid_at=datetime.utcnow(),
        )
        self.db.add(order)
        await self.db.flush()
        
        order_item = OrderItem(
            order_id=order.id,
            product_id=product_id,
            product_name="春季新款休闲外套",
            product_sku="SKU2024001",
            quantity=1,
            unit_price=Decimal("599.00"),
            total_amount=Decimal("599.00"),
            size="L",
            color="黑色",
        )
        self.db.add(order_item)
        await self.db.flush()
        
        return order


def get_order_service(db: AsyncSession) -> OrderService:
    return OrderService(db)
