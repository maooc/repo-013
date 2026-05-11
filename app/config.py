from decimal import Decimal
from typing import Optional

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql+asyncpg://aftersale:aftersale123@localhost:5432/aftersale_db"
    SYNC_DATABASE_URL: str = "postgresql://aftersale:aftersale123@localhost:5432/aftersale_db"
    
    JWT_SECRET_KEY: str = "your-super-secret-key-change-in-production-please-use-at-least-32-chars"
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    
    MAX_REFUND_AMOUNT_RATIO: Decimal = Decimal("1.0")
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
