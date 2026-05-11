from app.routers.auth import router as auth_router
from app.routers.orders import router as orders_router
from app.routers.after_sale import router as after_sale_router
from app.routers.audit import router as audit_router

__all__ = [
    "auth_router",
    "orders_router",
    "after_sale_router",
    "audit_router",
]
