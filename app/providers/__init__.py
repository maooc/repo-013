from app.providers.payment import MockPaymentProvider
from app.providers.logistics import MockLogisticsProvider
from app.providers.warehouse import MockWarehouseProvider

__all__ = [
    "MockPaymentProvider",
    "MockLogisticsProvider",
    "MockWarehouseProvider",
]


def get_payment_provider() -> MockPaymentProvider:
    return MockPaymentProvider()


def get_logistics_provider() -> MockLogisticsProvider:
    return MockLogisticsProvider()


def get_warehouse_provider() -> MockWarehouseProvider:
    return MockWarehouseProvider()
