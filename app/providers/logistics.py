import json
import uuid
from datetime import datetime
from typing import Any, Dict, Optional

from app.providers.base import BaseProvider


class MockLogisticsProvider(BaseProvider):
    async def execute(
        self,
        tracking_no: str,
        company: str = "mock_express",
    ) -> Dict[str, Any]:
        response = {
            "success": True,
            "tracking_no": tracking_no,
            "company": company,
            "status": "accepted",
            "message": "Mock 物流单号已登记",
            "registered_at": datetime.utcnow().isoformat(),
            "mock": True,
        }
        
        return response
    
    async def query_tracking(
        self,
        tracking_no: str,
        company: Optional[str] = None,
    ) -> Dict[str, Any]:
        return {
            "success": True,
            "tracking_no": tracking_no,
            "company": company or "mock_express",
            "status": "in_transit",
            "latest_event": "包裹已离开分拣中心",
            "events": [
                {"time": datetime.utcnow().isoformat(), "event": "包裹已离开分拣中心"},
                {"time": datetime.utcnow().isoformat(), "event": "包裹已到达分拣中心"},
                {"time": datetime.utcnow().isoformat(), "event": "快递员已揽收"},
            ],
            "mock": True,
        }
