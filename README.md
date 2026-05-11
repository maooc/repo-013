# 售后退款退货与逆向物流系统 MVP

> **重要提示**: 这是一个 MVP（Minimum Viable Product）版本，仅实现核心的退货退款闭环流程。不实现完整的逆向物流平台功能，不包含换货、仅退款、复杂优惠分摊、风控画像、Celery 重试和真实支付。

## 技术栈

- Python 3.12+
- FastAPI 0.115+
- SQLAlchemy 2.x
- Alembic
- PostgreSQL
- Dockerfile

## 核心特性

### 数据表（6张）

| 表名 | 说明 |
|------|------|
| users | 用户表（普通用户、客服、仓库） |
| orders | 订单表 |
| order_items | 订单项表 |
| after_sale_requests | 售后申请表 |
| refund_records | 退款记录表 |
| audit_logs | 审计日志表 |

### API（12个）

| 序号 | API | 说明 | 权限 |
|------|-----|------|------|
| 1 | POST /api/v1/auth/login | 登录 | 公开 |
| 2 | POST /api/v1/orders/sample | 创建示例订单 | 普通用户 |
| 3 | GET /api/v1/orders/{id} | 订单详情 | 普通用户 |
| 4 | POST /api/v1/after-sale | 发起售后 | 普通用户 |
| 5 | GET /api/v1/after-sale | 售后列表 | 登录用户 |
| 6 | GET /api/v1/after-sale/{id} | 售后详情 | 登录用户 |
| 7 | POST /api/v1/after-sale/{id}/approve | 客服通过 | 客服 |
| 8 | POST /api/v1/after-sale/{id}/reject | 客服驳回 | 客服 |
| 9 | POST /api/v1/after-sale/{id}/receive | 仓库验收通过 | 仓库 |
| 10 | POST /api/v1/after-sale/{id}/reject-warehouse | 仓库拒收 | 仓库 |
| 11 | POST /api/v1/after-sale/{id}/refund | 执行退款 | 客服 |
| 12 | GET /api/v1/audit | 审计日志查询 | 登录用户 |

### 状态机

```
requested → approved → waiting_return → received → refunded
    |           |            |              |
    v           v            v              v
 rejected     closed      rejected       closed
```

状态说明：
- `requested` - 用户已发起售后申请
- `approved` - 客服审核通过
- `rejected` - 申请被拒绝（客服或仓库）
- `waiting_return` - 等待用户退货
- `received` - 仓库已验收收货
- `refunded` - 已退款
- `closed` - 已关闭

### 企业级特征

1. **状态机**: 严格的状态流转控制，非法状态跳转直接拒绝
2. **退款幂等**: 退款接口使用 `refund_request_no` 作为幂等键，同一售后单重复调用退款接口只能生成一条 `refund_records`

### Mock Providers

- **Mock Payment Provider**: 只记录退款成功，不调用真实支付网关
- **Mock Logistics Provider**: 只保存用户填写的退货单号，不调用真实物流查询
- **Mock Warehouse Provider**: 只记录验收结果，不调用真实 WMS

## 快速开始

### Dockerfile 单容器启动（推荐）

```bash
# 1. 构建镜像
docker build -t after-sales-refund-return-logistics-system .

# 2. 启动服务
docker run -d -p 18013:8000 --name docker-question-013 after-sales-refund-return-logistics-system
```

镜像内已经安装 PostgreSQL，并在容器启动时自动创建数据库、执行 Alembic 迁移、写入种子数据，然后启动 FastAPI 服务，不需要额外的数据库容器。

### 访问服务

- API 文档: http://localhost:8000/docs
- OpenAPI JSON: http://localhost:8000/openapi.json
- 健康检查: http://localhost:8000/health

## 测试账号

| 角色 | 用户名 | 密码 |
|------|--------|------|
| 普通用户 | customer | customer123 |
| 客服 | cs | cs123 |
| 仓库 | warehouse | warehouse123 |

## 验收步骤

### 验收场景

用户登录查看订单 → 发起退货退款 → 客服审核通过 → 仓库验收 → 执行退款 → 验证幂等性

---

### 步骤 1: 用户登录并获取 Token

**curl 示例:**
```bash
# 普通用户登录
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=customer&password=customer123"
```

**响应:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

保存 `access_token`，后续请求需要使用。

---

### 步骤 2: 查看订单列表和详情

**curl 示例:**
```bash
# 查看订单列表
CUSTOMER_TOKEN="your_customer_token_here"

curl -X GET "http://localhost:8000/api/v1/orders" \
  -H "Authorization: Bearer $CUSTOMER_TOKEN"
```

如果没有订单，可以创建一个示例订单：

```bash
# 创建示例订单
curl -X POST "http://localhost:8000/api/v1/orders/sample" \
  -H "Authorization: Bearer $CUSTOMER_TOKEN"
```

**查看订单详情:**
```bash
# 获取订单 ID
ORDER_ID="your_order_id_here"

curl -X GET "http://localhost:8000/api/v1/orders/$ORDER_ID" \
  -H "Authorization: Bearer $CUSTOMER_TOKEN"
```

---

### 步骤 3: 发起退货退款申请

**curl 示例:**
```bash
# 退款金额不能超过订单可退金额
curl -X POST "http://localhost:8000/api/v1/after-sale" \
  -H "Authorization: Bearer $CUSTOMER_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "order_id": "'"$ORDER_ID"'",
    "refund_amount": 599.00,
    "reason": "衣服尺码不合适，需要退货",
    "description": "购买的L码偏大，想换成M码或者退款",
    "return_tracking_no": "SF1234567890",
    "return_company": "顺丰速运"
  }'
```

**响应:** 保存售后单 `id` 为 `AFTER_SALE_ID`

---

### 步骤 4: 客服审核通过

**curl 示例:**
```bash
# 客服登录
CS_TOKEN=$(curl -s -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=cs&password=cs123" | jq -r '.access_token')

AFTER_SALE_ID="your_after_sale_id_here"

# 客服审核通过
curl -X POST "http://localhost:8000/api/v1/after-sale/$AFTER_SALE_ID/approve" \
  -H "Authorization: Bearer $CS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "remark": "审核通过，请等待仓库验收",
    "return_tracking_no": "SF1234567890",
    "return_company": "顺丰速运"
  }'
```

---

### 步骤 5: 仓库验收通过

**curl 示例:**
```bash
# 仓库登录
WAREHOUSE_TOKEN=$(curl -s -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=warehouse&password=warehouse123" | jq -r '.access_token')

# 仓库验收通过
curl -X POST "http://localhost:8000/api/v1/after-sale/$AFTER_SALE_ID/receive" \
  -H "Authorization: Bearer $WAREHOUSE_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "remark": "商品完好，已入库"
  }'
```

---

### 步骤 6: 执行退款

**curl 示例:**
```bash
# 使用客服 Token 执行退款
# 注意：refund_request_no 是幂等键，同一值多次调用只生成一条记录
REFUND_REQUEST_NO="REFUND_$(date +%Y%m%d)_001"

curl -X POST "http://localhost:8000/api/v1/after-sale/$AFTER_SALE_ID/refund" \
  -H "Authorization: Bearer $CS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "refund_request_no": "'"$REFUND_REQUEST_NO"'",
    "remark": "已完成退款"
  }'
```

---

### 步骤 7: 验证退款幂等性

**curl 示例:**
```bash
# 使用相同的 refund_request_no 再次调用退款接口
# 注意：应该返回已存在的退款记录，而不是创建新的
curl -X POST "http://localhost:8000/api/v1/after-sale/$AFTER_SALE_ID/refund" \
  -H "Authorization: Bearer $CS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "refund_request_no": "'"$REFUND_REQUEST_NO"'",
    "remark": "重复退款测试"
  }'
```

**验证结果:**
1. 第二次调用应该返回相同的退款记录（相同的 `id` 和 `refund_no`）
2. 查询数据库，`refund_records` 表中应该只有一条记录

---

### 步骤 8: 查看售后详情和审计日志

**curl 示例:**
```bash
# 查看售后详情
curl -X GET "http://localhost:8000/api/v1/after-sale/$AFTER_SALE_ID" \
  -H "Authorization: Bearer $CS_TOKEN"

# 查看审计日志
curl -X GET "http://localhost:8000/api/v1/audit" \
  -H "Authorization: Bearer $CS_TOKEN"
```

---

## 完整 curl 脚本示例

```bash
#!/bin/bash

BASE_URL="http://localhost:8000"

echo "=== 步骤1: 用户登录 ==="
CUSTOMER_TOKEN=$(curl -s -X POST "$BASE_URL/api/v1/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=customer&password=customer123" | python3 -c "import sys,json; print(json.load(sys.stdin)['access_token'])")
echo "Customer Token: $CUSTOMER_TOKEN"

echo ""
echo "=== 步骤2: 创建示例订单 ==="
ORDER_RESPONSE=$(curl -s -X POST "$BASE_URL/api/v1/orders/sample" \
  -H "Authorization: Bearer $CUSTOMER_TOKEN")
ORDER_ID=$(echo $ORDER_RESPONSE | python3 -c "import sys,json; print(json.load(sys.stdin)['id'])")
echo "Order ID: $ORDER_ID"

echo ""
echo "=== 步骤3: 发起售后申请 ==="
AFTER_SALE_RESPONSE=$(curl -s -X POST "$BASE_URL/api/v1/after-sale" \
  -H "Authorization: Bearer $CUSTOMER_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "order_id": "'"$ORDER_ID"'",
    "refund_amount": 599.00,
    "reason": "尺码不合适",
    "return_tracking_no": "SF9876543210"
  }')
AFTER_SALE_ID=$(echo $AFTER_SALE_RESPONSE | python3 -c "import sys,json; print(json.load(sys.stdin)['id'])")
echo "After Sale ID: $AFTER_SALE_ID"

echo ""
echo "=== 步骤4: 客服审核通过 ==="
CS_TOKEN=$(curl -s -X POST "$BASE_URL/api/v1/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=cs&password=cs123" | python3 -c "import sys,json; print(json.load(sys.stdin)['access_token'])")

curl -s -X POST "$BASE_URL/api/v1/after-sale/$AFTER_SALE_ID/approve" \
  -H "Authorization: Bearer $CS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"remark": "审核通过"}'
echo "客服审核通过"

echo ""
echo "=== 步骤5: 仓库验收 ==="
WAREHOUSE_TOKEN=$(curl -s -X POST "$BASE_URL/api/v1/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=warehouse&password=warehouse123" | python3 -c "import sys,json; print(json.load(sys.stdin)['access_token'])")

curl -s -X POST "$BASE_URL/api/v1/after-sale/$AFTER_SALE_ID/receive" \
  -H "Authorization: Bearer $WAREHOUSE_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"remark": "商品完好"}'
echo "仓库验收通过"

echo ""
echo "=== 步骤6: 执行退款 ==="
REFUND_NO="TEST_REFUND_$(date +%Y%m%d%H%M%S)"
REFUND1=$(curl -s -X POST "$BASE_URL/api/v1/after-sale/$AFTER_SALE_ID/refund" \
  -H "Authorization: Bearer $CS_TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"refund_request_no\": \"$REFUND_NO\"}")
echo "第一次退款完成"

echo ""
echo "=== 步骤7: 重复退款验证幂等 ==="
REFUND2=$(curl -s -X POST "$BASE_URL/api/v1/after-sale/$AFTER_SALE_ID/refund" \
  -H "Authorization: Bearer $CS_TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"refund_request_no\": \"$REFUND_NO\"}")
echo "第二次退款（幂等返回）"

echo ""
echo "=== 验证: 两次退款记录是否相同 ==="
REFUND1_ID=$(echo $REFUND1 | python3 -c "import sys,json; print(json.load(sys.stdin)['id'])")
REFUND2_ID=$(echo $REFUND2 | python3 -c "import sys,json; print(json.load(sys.stdin)['id'])")

if [ "$REFUND1_ID" = "$REFUND2_ID" ]; then
  echo "✅ 幂等验证通过！两次退款返回相同记录 ID: $REFUND1_ID"
else
  echo "❌ 幂等验证失败！两次返回不同 ID: $REFUND1_ID vs $REFUND2_ID"
fi
```

## 本地开发

### 环境要求

- Python 3.12+
- PostgreSQL 15+

### 安装依赖

```bash
# 创建虚拟环境
python3.12 -m venv venv
source venv/bin/activate

# 安装依赖
pip install -e ".[dev]"
```

### 数据库设置

```bash
# 启动 PostgreSQL（本地安装或自行准备数据库）

# 执行迁移
alembic revision --autogenerate -m "Initial"
alembic upgrade head

# 种子数据
python -m scripts.seed
```

### 启动服务

```bash
uvicorn app.main:app --reload --port 8000
```

## 注意事项

1. **MVP 限制**: 这是最小可行产品，不包含生产环境所需的完整功能
2. **金额精度**: 所有金额使用 `Decimal` 类型，避免浮点数精度问题
3. **Mock 依赖**: 支付、物流、仓库系统全部是 Mock，不与真实外部系统交互
4. **幂等键**: 退款接口必须传入 `refund_request_no`，确保幂等性
5. **状态机**: 状态跳转严格受限，尝试非法跳转将返回错误

## 目录结构

```
fastapi-schema/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI 入口
│   ├── config.py               # 配置
│   ├── database.py             # 数据库连接
│   ├── auth/                   # JWT 认证
│   │   ├── __init__.py
│   │   ├── jwt.py
│   │   └── dependencies.py
│   ├── core/                   # 核心组件
│   │   ├── __init__.py
│   │   └── state_machine.py    # 状态机
│   ├── models/                 # 数据模型
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── order.py
│   │   ├── after_sale.py
│   │   ├── refund.py
│   │   └── audit.py
│   ├── schemas/                # Pydantic 模型
│   │   ├── __init__.py
│   │   ├── common.py
│   │   ├── user.py
│   │   ├── order.py
│   │   ├── after_sale.py
│   │   └── audit.py
│   ├── services/               # 业务逻辑
│   │   ├── __init__.py
│   │   ├── user_service.py
│   │   ├── order_service.py
│   │   ├── after_sale_service.py
│   │   └── audit_service.py
│   ├── providers/              # Mock 服务商
│   │   ├── __init__.py
│   │   ├── base.py
│   │   ├── payment.py
│   │   ├── logistics.py
│   │   └── warehouse.py
│   └── routers/                # API 路由
│       ├── __init__.py
│       ├── auth.py
│       ├── orders.py
│       ├── after_sale.py
│       └── audit.py
├── migrations/                 # Alembic 迁移
│   ├── __init__.py
│   ├── env.py
│   └── versions/
│       └── __init__.py
├── scripts/                    # 脚本
│   ├── __init__.py
│   └── seed.py                 # 种子数据
├── pyproject.toml
├── Dockerfile
├── alembic.ini
├── .env.example
└── README.md
```
