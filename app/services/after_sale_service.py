import json
from datetime import datetime
from decimal import Decimal
from typing import List, Optional
from uuid import UUID, uuid4

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.state_machine import validate_transition, InvalidStateTransitionError
from app.models.after_sale import AfterSaleRequest, AfterSaleStatus, AfterSaleType
from app.models.order import Order, OrderStatus
from app.models.refund import RefundRecord, RefundStatus
from app.models.user import User
from app.providers import get_payment_provider, get_logistics_provider, get_warehouse_provider
from app.services.audit_service import AuditService, AuditAction


class AfterSaleService:
    def __init__(self, db: AsyncSession):
        self.db = db

    def _generate_request_no(self) -> str:
        import time
        timestamp = int(time.time() * 1000)
        random_suffix = uuid4().hex[:6].upper()
        return f"AS{timestamp}{random_suffix}"

    def _generate_refund_no(self) -> str:
        import time
        timestamp = int(time.time() * 1000)
        random_suffix = uuid4().hex[:6].upper()
        return f"RF{timestamp}{random_suffix}"

    async def get_by_id(
        self, 
        request_id: UUID, 
        user_id: Optional[UUID] = None,
    ) -> Optional[AfterSaleRequest]:
        query = select(AfterSaleRequest).options(
            selectinload(AfterSaleRequest.order).selectinload(Order.items),
            selectinload(AfterSaleRequest.refund_records),
        ).where(AfterSaleRequest.id == request_id)
        
        if user_id:
            query = query.where(AfterSaleRequest.user_id == user_id)
        
        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def list_requests(
        self,
        user_id: Optional[UUID] = None,
        status: Optional[str] = None,
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[AfterSaleRequest], int]:
        query = select(AfterSaleRequest).options(
            selectinload(AfterSaleRequest.order).selectinload(Order.items),
        )
        
        if user_id:
            query = query.where(AfterSaleRequest.user_id == user_id)
        if status:
            query = query.where(AfterSaleRequest.status == status)
        
        count_query = select(func.count()).select_from(query.subquery())
        count_result = await self.db.execute(count_query)
        total = count_result.scalar() or 0
        
        query = query.order_by(AfterSaleRequest.created_at.desc())
        query = query.offset((page - 1) * page_size).limit(page_size)
        
        result = await self.db.execute(query)
        requests = result.scalars().unique().all()
        
        return list(requests), total

    async def create_request(
        self,
        user_id: UUID,
        order_id: UUID,
        refund_amount: Decimal,
        reason: str,
        description: Optional[str] = None,
        evidence_images: Optional[str] = None,
        return_tracking_no: Optional[str] = None,
        return_company: Optional[str] = None,
        operator: Optional[User] = None,
    ) -> AfterSaleRequest:
        order_result = await self.db.execute(
            select(Order).where(Order.id == order_id, Order.user_id == user_id)
        )
        order = order_result.scalar_one_or_none()
        
        if not order:
            raise ValueError("订单不存在或不属于当前用户")
        
        if order.status != OrderStatus.PAID and order.status != OrderStatus.DELIVERED:
            raise ValueError("只有已支付或已签收的订单才能发起售后")
        
        if refund_amount <= Decimal("0"):
            raise ValueError("退款金额必须大于0")
        
        if refund_amount > order.refundable_amount:
            raise ValueError(f"退款金额不能超过订单可退金额: {order.refundable_amount}")
        
        existing_result = await self.db.execute(
            select(AfterSaleRequest).where(
                AfterSaleRequest.order_id == order_id,
                AfterSaleRequest.status.notin_([AfterSaleStatus.REJECTED, AfterSaleStatus.CLOSED, AfterSaleStatus.REFUNDED]),
            )
        )
        existing = existing_result.scalar_one_or_none()
        if existing:
            raise ValueError(f"该订单已有进行中的售后申请: {existing.request_no}")
        
        request_no = self._generate_request_no()
        
        request = AfterSaleRequest(
            request_no=request_no,
            order_id=order_id,
            user_id=user_id,
            type=AfterSaleType.RETURN_REFUND,
            status=AfterSaleStatus.REQUESTED,
            refund_amount=refund_amount,
            reason=reason,
            description=description,
            evidence_images=evidence_images,
            return_tracking_no=return_tracking_no,
            return_company=return_company,
        )
        self.db.add(request)
        await self.db.flush()
        
        audit_service = AuditService(self.db)
        await audit_service.create_log(
            action=AuditAction.CREATE_AFTER_SALE,
            operator=operator,
            target_type="after_sale_request",
            target_id=request.id,
            new_status=AfterSaleStatus.REQUESTED,
            detail={
                "request_no": request_no,
                "order_id": str(order_id),
                "refund_amount": str(refund_amount),
                "reason": reason,
            },
        )
        
        return request

    async def cs_approve(
        self,
        request_id: UUID,
        operator: User,
        remark: Optional[str] = None,
        return_tracking_no: Optional[str] = None,
        return_company: Optional[str] = None,
    ) -> AfterSaleRequest:
        request = await self.get_by_id(request_id)
        if not request:
            raise ValueError("售后申请不存在")
        
        old_status = request.status
        validate_transition(old_status, AfterSaleStatus.APPROVED, "客服审核")
        
        request.status = AfterSaleStatus.APPROVED
        request.cs_operator_id = operator.id
        request.cs_remark = remark
        
        if return_tracking_no:
            request.return_tracking_no = return_tracking_no
        if return_company:
            request.return_company = return_company
        
        await self.db.flush()
        
        if return_tracking_no:
            logistics_provider = get_logistics_provider()
            await logistics_provider.execute(
                tracking_no=return_tracking_no,
                company=return_company or "mock_express",
            )
        
        audit_service = AuditService(self.db)
        await audit_service.create_log(
            action=AuditAction.CS_APPROVE,
            operator=operator,
            target_type="after_sale_request",
            target_id=request.id,
            old_status=old_status,
            new_status=AfterSaleStatus.APPROVED,
            detail={
                "request_no": request.request_no,
                "cs_remark": remark,
                "return_tracking_no": return_tracking_no,
            },
        )
        
        return request

    async def cs_reject(
        self,
        request_id: UUID,
        operator: User,
        remark: Optional[str] = None,
    ) -> AfterSaleRequest:
        request = await self.get_by_id(request_id)
        if not request:
            raise ValueError("售后申请不存在")
        
        old_status = request.status
        validate_transition(old_status, AfterSaleStatus.REJECTED, "客服驳回")
        
        request.status = AfterSaleStatus.REJECTED
        request.cs_operator_id = operator.id
        request.cs_remark = remark
        
        await self.db.flush()
        
        audit_service = AuditService(self.db)
        await audit_service.create_log(
            action=AuditAction.CS_REJECT,
            operator=operator,
            target_type="after_sale_request",
            target_id=request.id,
            old_status=old_status,
            new_status=AfterSaleStatus.REJECTED,
            detail={
                "request_no": request.request_no,
                "cs_remark": remark,
            },
        )
        
        return request

    async def warehouse_receive(
        self,
        request_id: UUID,
        operator: User,
        remark: Optional[str] = None,
    ) -> AfterSaleRequest:
        request = await self.get_by_id(request_id)
        if not request:
            raise ValueError("售后申请不存在")
        
        if request.status == AfterSaleStatus.APPROVED:
            old_status = AfterSaleStatus.APPROVED
            validate_transition(old_status, AfterSaleStatus.WAITING_RETURN, "等待用户退货")
            request.status = AfterSaleStatus.WAITING_RETURN
            validate_transition(AfterSaleStatus.WAITING_RETURN, AfterSaleStatus.RECEIVED, "仓库验收")
            old_status = AfterSaleStatus.WAITING_RETURN
        else:
            old_status = request.status
            validate_transition(old_status, AfterSaleStatus.RECEIVED, "仓库验收")
        
        request.status = AfterSaleStatus.RECEIVED
        request.warehouse_operator_id = operator.id
        request.warehouse_remark = remark
        
        await self.db.flush()
        
        warehouse_provider = get_warehouse_provider()
        await warehouse_provider.execute(
            action="receive",
            after_sale_request_no=request.request_no,
            tracking_no=request.return_tracking_no,
            operator_id=str(operator.id),
            remark=remark,
        )
        
        audit_service = AuditService(self.db)
        await audit_service.create_log(
            action=AuditAction.WAREHOUSE_RECEIVE,
            operator=operator,
            target_type="after_sale_request",
            target_id=request.id,
            old_status=old_status,
            new_status=AfterSaleStatus.RECEIVED,
            detail={
                "request_no": request.request_no,
                "warehouse_remark": remark,
            },
        )
        
        return request

    async def warehouse_reject(
        self,
        request_id: UUID,
        operator: User,
        remark: Optional[str] = None,
    ) -> AfterSaleRequest:
        request = await self.get_by_id(request_id)
        if not request:
            raise ValueError("售后申请不存在")
        
        old_status = request.status
        validate_transition(old_status, AfterSaleStatus.REJECTED, "仓库拒收")
        
        request.status = AfterSaleStatus.REJECTED
        request.warehouse_operator_id = operator.id
        request.warehouse_remark = remark
        
        await self.db.flush()
        
        warehouse_provider = get_warehouse_provider()
        await warehouse_provider.execute(
            action="reject",
            after_sale_request_no=request.request_no,
            tracking_no=request.return_tracking_no,
            operator_id=str(operator.id),
            remark=remark,
        )
        
        audit_service = AuditService(self.db)
        await audit_service.create_log(
            action=AuditAction.WAREHOUSE_REJECT,
            operator=operator,
            target_type="after_sale_request",
            target_id=request.id,
            old_status=old_status,
            new_status=AfterSaleStatus.REJECTED,
            detail={
                "request_no": request.request_no,
                "warehouse_remark": remark,
            },
        )
        
        return request

    async def execute_refund(
        self,
        request_id: UUID,
        refund_request_no: str,
        operator: User,
        remark: Optional[str] = None,
    ) -> tuple[RefundRecord, bool]:
        existing_result = await self.db.execute(
            select(RefundRecord).where(RefundRecord.refund_request_no == refund_request_no)
        )
        existing_refund = existing_result.scalar_one_or_none()
        
        if existing_refund:
            return existing_refund, False
        
        request = await self.get_by_id(request_id)
        if not request:
            raise ValueError("售后申请不存在")
        
        old_status = request.status
        validate_transition(old_status, AfterSaleStatus.REFUNDED, "执行退款")
        
        order = request.order
        if not order:
            raise ValueError("订单不存在")
        
        refund_amount = request.refund_amount
        if refund_amount > order.refundable_amount:
            raise ValueError(f"退款金额不能超过订单可退金额: {order.refundable_amount}")
        
        payment_provider = get_payment_provider()
        payment_response = await payment_provider.execute(
            refund_request_no=refund_request_no,
            amount=refund_amount,
            order_no=order.order_no,
            user_id=str(request.user_id),
        )
        
        refund_no = self._generate_refund_no()
        refund_record = RefundRecord(
            refund_no=refund_no,
            after_sale_id=request.id,
            order_id=order.id,
            user_id=request.user_id,
            refund_request_no=refund_request_no,
            amount=refund_amount,
            status=RefundStatus.SUCCESS,
            payment_method=payment_response.get("payment_method", "mock_alipay"),
            payment_trade_no=payment_response.get("trade_no"),
            operator_id=operator.id,
            remark=remark,
            mock_response=json.dumps(payment_response, ensure_ascii=False),
            processed_at=datetime.utcnow(),
        )
        self.db.add(refund_record)
        
        request.status = AfterSaleStatus.REFUNDED
        request.refund_request_no = refund_request_no
        
        order.refunded_amount += refund_amount
        if order.refunded_amount >= order.paid_amount:
            order.status = OrderStatus.REFUNDED
        
        await self.db.flush()
        
        audit_service = AuditService(self.db)
        await audit_service.create_log(
            action=AuditAction.EXECUTE_REFUND,
            operator=operator,
            target_type="after_sale_request",
            target_id=request.id,
            old_status=old_status,
            new_status=AfterSaleStatus.REFUNDED,
            detail={
                "request_no": request.request_no,
                "refund_no": refund_no,
                "refund_request_no": refund_request_no,
                "refund_amount": str(refund_amount),
                "payment_trade_no": payment_response.get("trade_no"),
            },
        )
        
        return refund_record, True

    async def get_refund_record(
        self,
        refund_request_no: str,
    ) -> Optional[RefundRecord]:
        result = await self.db.execute(
            select(RefundRecord).where(RefundRecord.refund_request_no == refund_request_no)
        )
        return result.scalar_one_or_none()


def get_after_sale_service(db: AsyncSession) -> AfterSaleService:
    return AfterSaleService(db)
