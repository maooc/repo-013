import json
import uuid
from datetime import datetime
from decimal import Decimal
from typing import Any, Dict

from app.providers.base import BaseProvider


class MockPaymentProvider(BaseProvider):
    async def execute(
        self,
        refund_request_no: str,
        amount: Decimal,
        order_no: str,
        user_id: str,
        payment_method: str = "mock_alipay",
    ) -> Dict[str, Any]:
        trade_no = f"MOCK_REF_{uuid.uuid4().hex[:16].upper()}"
        
        response = {
            "success": True,
            "refund_request_no": refund_request_no,
            "trade_no": trade_no,
            "amount": str(amount),
            "order_no": order_no,
            "user_id": str(user_id),
            "payment_method": payment_method,
            "status": "SUCCESS",
            "message": "Mock 退款成功",
            "processed_at": datetime.utcnow().isoformat(),
            "mock": True,
        }
        
        return response
    
    async def query_refund(self, refund_request_no: str) -> Dict[str, Any]:
        return {
            "success": True,
            "refund_request_no": refund_request_no,
            "status": "SUCCESS",
            "message": "Mock 查询成功",
            "mock": True,
        }
