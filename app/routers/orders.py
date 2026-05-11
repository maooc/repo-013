from typing import Annotated, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth import get_current_customer
from app.database import get_db
from app.models.user import User
from app.schemas import OrderResponse, MessageResponse, PaginatedResponse
from app.services import OrderService, get_order_service

router = APIRouter(prefix="/api/v1/orders", tags=["订单"])


@router.post("/sample", response_model=OrderResponse)
async def create_sample_order(
    current_user: Annotated[User, Depends(get_current_customer)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    order_service = get_order_service(db)
    
    try:
        order = await order_service.create_sample_order(user_id=current_user.id)
        await db.commit()
        
        order_result = await order_service.get_by_id(order_id=order.id)
        return order_result
        
    except ValueError as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )


@router.get("/{order_id}", response_model=OrderResponse)
async def get_order_detail(
    order_id: UUID,
    current_user: Annotated[User, Depends(get_current_customer)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    order_service = get_order_service(db)
    order = await order_service.get_by_id(order_id=order_id, user_id=current_user.id)
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="订单不存在",
        )
    
    return order


@router.get("", response_model=PaginatedResponse[OrderResponse])
async def list_orders(
    current_user: Annotated[User, Depends(get_current_customer)],
    db: Annotated[AsyncSession, Depends(get_db)],
    status: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
):
    order_service = get_order_service(db)
    orders, total = await order_service.list_by_user(
        user_id=current_user.id,
        status=status,
        page=page,
        page_size=page_size,
    )
    
    total_pages = (total + page_size - 1) // page_size if page_size > 0 else 0
    
    return PaginatedResponse(
        items=orders,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )
