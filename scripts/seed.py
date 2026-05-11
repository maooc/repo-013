import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import datetime
from decimal import Decimal
from uuid import uuid4

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy import select

from app.config import settings
from app.auth.jwt import get_password_hash
from app.models.user import User, UserRole
from app.models.order import Order, OrderItem, OrderStatus
from app.models.after_sale import AfterSaleRequest, AfterSaleStatus, AfterSaleType
from app.models.refund import RefundRecord, RefundStatus
from app.models.audit import AuditLog


engine = create_async_engine(settings.DATABASE_URL, echo=False)
async_session_maker = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def create_test_users(session: AsyncSession) -> dict:
    existing = await session.execute(select(User).where(User.username.in_(["customer", "cs", "warehouse"])))
    existing_users = existing.scalars().all()
    
    if existing_users:
        return {u.username: u for u in existing_users}
    
    users = {
        "customer": User(
            username="customer",
            email="customer@example.com",
            hashed_password=get_password_hash("customer123"),
            role=UserRole.CUSTOMER,
        ),
        "cs": User(
            username="cs",
            email="cs@example.com",
            hashed_password=get_password_hash("cs123"),
            role=UserRole.CUSTOMER_SERVICE,
        ),
        "warehouse": User(
            username="warehouse",
            email="warehouse@example.com",
            hashed_password=get_password_hash("warehouse123"),
            role=UserRole.WAREHOUSE,
        ),
    }
    
    for user in users.values():
        session.add(user)
    
    await session.commit()
    
    for username, user in users.items():
        await session.refresh(user)
    
    return users


async def create_sample_orders(session: AsyncSession, customer: User):
    existing = await session.execute(select(Order).where(Order.user_id == customer.id))
    existing_orders = existing.scalars().all()
    
    if existing_orders:
        return existing_orders[0]
    
    import time
    timestamp = int(time.time() * 1000)
    random_suffix = uuid4().hex[:6].upper()
    order_no = f"ORD{timestamp}{random_suffix}"
    
    order = Order(
        order_no=order_no,
        user_id=customer.id,
        status=OrderStatus.PAID,
        total_amount=Decimal("599.00"),
        paid_amount=Decimal("599.00"),
        refunded_amount=Decimal("0.00"),
        shipping_address="北京市朝阳区某某街道123号 张三 13800138000",
        paid_at=datetime.utcnow(),
    )
    session.add(order)
    await session.flush()
    
    order_item = OrderItem(
        order_id=order.id,
        product_id=uuid4(),
        product_name="春季新款休闲外套",
        product_sku="SKU2024001",
        quantity=1,
        unit_price=Decimal("599.00"),
        total_amount=Decimal("599.00"),
        size="L",
        color="黑色",
    )
    session.add(order_item)
    
    await session.commit()
    await session.refresh(order)
    
    return order


async def seed_data():
    print("开始初始化种子数据...")
    
    async with async_session_maker() as session:
        print("创建测试用户...")
        users = await create_test_users(session)
        print(f"  - 普通用户: {users['customer'].username} / customer123")
        print(f"  - 客服用户: {users['cs'].username} / cs123")
        print(f"  - 仓库用户: {users['warehouse'].username} / warehouse123")
        
        print("\n创建示例订单...")
        order = await create_sample_orders(session, users["customer"])
        print(f"  - 订单号: {order.order_no}")
        print(f"  - 订单金额: {order.total_amount}")
        
    print("\n种子数据初始化完成！")
    print("\n测试账号：")
    print("  普通用户: username=customer, password=customer123")
    print("  客服用户: username=cs, password=cs123")
    print("  仓库用户: username=warehouse, password=warehouse123")


if __name__ == "__main__":
    asyncio.run(seed_data())
