from abc import ABC, abstractmethod
from typing import Any, Dict, Optional

from sqlalchemy.ext.asyncio import AsyncSession


class BaseProvider(ABC):
    @abstractmethod
    async def execute(self, *args, **kwargs) -> Dict[str, Any]:
        pass
