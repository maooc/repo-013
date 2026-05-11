import math
from typing import Annotated, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth import (
    get_current_customer,
    get_current_customer_service,
    get_current_warehouse,
    get_current_user,
)
from app.core.state_machine import InvalidStateTransitionError
from app.database import get_db
from app.models.user import User
from app.schemas import (
    AfterSaleCreate,
    AfterSaleReview,
    WarehouseReview,
    RefundRequest,
    AfterSaleResponse,
    RefundRecordResponse,
    MessageResponse,
    PaginatedResponse,
)
from app.services import AfterSaleService, get_after_sale_service

router = APIRouter(prefix="/api/v1/after-sale", tags=["售后"])


@router.post("", response_model=AfterSaleResponse)
async def create_after_sale(
    data: AfterSaleCreate,
    current_user: Annotated[User, Depends(get_current_customer)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    service = get_after_sale_service(db)
    
    try:
        request = await service.create_request(
            user_id=current_user.id,
            order_id=data.order_id,
            refund_amount=data.refund_amount,
            reason=data.reason,
            description=data.description,
            evidence_images=data.evidence_images,
            return_tracking_no=data.return_tracking_no,
            return_company=data.return_company,
            operator=current_user,
        )
        await db.commit()
        
        result = await service.get_by_id(request_id=request.id)
        return result
        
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


@router.get("", response_model=PaginatedResponse[AfterSaleResponse])
async def list_after_sales(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
    status: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
):
    service = get_after_sale_service(db)
    
    user_id = None
    if current_user.role == "customer":
        user_id = current_user.id
    
    requests, total = await service.list_requests(
        user_id=user_id,
        status=status,
        page=page,
        page_size=page_size,
    )
    
    total_pages = (total + page_size - 1) // page_size if page_size > 0 else 0
    
    return PaginatedResponse(
        items=requests,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


@router.get("/{request_id}", response_model=AfterSaleResponse)
async def get_after_sale_detail(
    request_id: UUID,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    service = get_after_sale_service(db)
    
    user_id = None
    if current_user.role == "customer":
        user_id = current_user.id
    
    request = await service.get_by_id(request_id=request_id, user_id=user_id)
    
    if not request:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="售后申请不存在",
        )
    
    return request


@router.post("/{request_id}/approve", response_model=AfterSaleResponse)
async def cs_approve(
    request_id: UUID,
    data: AfterSaleReview,
    current_user: Annotated[User, Depends(get_current_customer_service)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    service = get_after_sale_service(db)
    
    try:
        request = await service.cs_approve(
            request_id=request_id,
            operator=current_user,
            remark=data.remark,
            return_tracking_no=data.return_tracking_no,
            return_company=data.return_company,
        )
        await db.commit()
        
        result = await service.get_by_id(request_id=request.id)
        return result
        
    except ValueError as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except InvalidStateTransitionError as e:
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


@router.post("/{request_id}/reject", response_model=AfterSaleResponse)
async def cs_reject(
    request_id: UUID,
    data: AfterSaleReview,
    current_user: Annotated[User, Depends(get_current_customer_service)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    service = get_after_sale_service(db)
    
    try:
        request = await service.cs_reject(
            request_id=request_id,
            operator=current_user,
            remark=data.remark,
        )
        await db.commit()
        
        result = await service.get_by_id(request_id=request.id)
        return result
        
    except ValueError as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except InvalidStateTransitionError as e:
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


@router.post("/{request_id}/receive", response_model=AfterSaleResponse)
async def warehouse_receive(
    request_id: UUID,
    data: WarehouseReview,
    current_user: Annotated[User, Depends(get_current_warehouse)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    service = get_after_sale_service(db)
    
    try:
        request = await service.warehouse_receive(
            request_id=request_id,
            operator=current_user,
            remark=data.remark,
        )
        await db.commit()
        
        result = await service.get_by_id(request_id=request.id)
        return result
        
    except ValueError as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except InvalidStateTransitionError as e:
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


@router.post("/{request_id}/reject-warehouse", response_model=AfterSaleResponse)
async def warehouse_reject(
    request_id: UUID,
    data: WarehouseReview,
    current_user: Annotated[User, Depends(get_current_warehouse)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    service = get_after_sale_service(db)
    
    try:
        request = await service.warehouse_reject(
            request_id=request_id,
            operator=current_user,
            remark=data.remark,
        )
        await db.commit()
        
        result = await service.get_by_id(request_id=request.id)
        return result
        
    except ValueError as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except InvalidStateTransitionError as e:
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


@router.post("/{request_id}/refund", response_model=RefundRecordResponse)
async def execute_refund(
    request_id: UUID,
    data: RefundRequest,
    current_user: Annotated[User, Depends(get_current_customer_service)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    service = get_after_sale_service(db)
    
    try:
        refund_record, is_new = await service.execute_refund(
            request_id=request_id,
            refund_request_no=data.refund_request_no,
            operator=current_user,
            remark=data.remark,
        )
        await db.commit()
        
        return refund_record
        
    except ValueError as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except InvalidStateTransitionError as e:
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
