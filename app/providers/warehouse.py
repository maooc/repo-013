import json
import uuid
from datetime import datetime
from typing import Any, Dict, Optional

from app.providers.base import BaseProvider


class MockWarehouseProvider(BaseProvider):
    async def execute(
        self,
        action: str,
        after_sale_request_no: str,
        tracking_no: Optional[str] = None,
        operator_id: Optional[str] = None,
        remark: Optional[str] = None,
    ) -> Dict[str, Any]:
        if action == "receive":
            return await self._process_receive(
                after_sale_request_no=after_sale_request_no,
                tracking_no=tracking_no,
                operator_id=operator_id,
                remark=remark,
            )
        elif action == "reject":
            return await self._process_reject(
                after_sale_request_no=after_sale_request_no,
                tracking_no=tracking_no,
                operator_id=operator_id,
                remark=remark,
            )
        else:
            return {
                "success": False,
                "error": f"Unknown action: {action}",
                "mock": True,
            }
    
    async def _process_receive(
        self,
        after_sale_request_no: str,
        tracking_no: Optional[str],
        operator_id: Optional[str],
        remark: Optional[str],
    ) -> Dict[str, Any]:
        return {
            "success": True,
            "action": "receive",
            "after_sale_request_no": after_sale_request_no,
            "tracking_no": tracking_no,
            "operator_id": str(operator_id) if operator_id else None,
            "remark": remark,
            "status": "received",
            "message": "Mock 仓库已验收通过",
            "received_at": datetime.utcnow().isoformat(),
            "inspection_result": "商品完好，符合退货条件",
            "mock": True,
        }
    
    async def _process_reject(
        self,
        after_sale_request_no: str,
        tracking_no: Optional[str],
        operator_id: Optional[str],
        remark: Optional[str],
    ) -> Dict[str, Any]:
        return {
            "success": True,
            "action": "reject",
            "after_sale_request_no": after_sale_request_no,
            "tracking_no": tracking_no,
            "operator_id": str(operator_id) if operator_id else None,
            "remark": remark,
            "status": "rejected",
            "message": "Mock 仓库已拒收",
            "rejected_at": datetime.utcnow().isoformat(),
            "reject_reason": remark or "商品损坏，不符合退货条件",
            "mock": True,
        }
