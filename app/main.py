from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import auth_router, orders_router, after_sale_router, audit_router


app = FastAPI(
    title="售后退款退货与逆向物流系统 MVP",
    description="服饰电商售后场景 - 退货退款一条闭环",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(orders_router)
app.include_router(after_sale_router)
app.include_router(audit_router)


@app.get("/")
async def root():
    return {
        "name": "售后退款退货与逆向物流系统",
        "version": "0.1.0",
        "status": "running",
        "docs": "/docs",
        "openapi": "/openapi.json",
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}
