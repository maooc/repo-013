#!/usr/bin/env python3
"""验证所有模块导入链是否正常"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def verify_imports():
    errors = []
    
    print("=" * 60)
    print("验证模块导入链...")
    print("=" * 60)
    
    # 1. 基础配置
    print("\n[1/6] 验证配置模块...")
    try:
        from app.config import settings
        print(f"  ✅ app.config 导入成功")
        print(f"    - DATABASE_URL: {settings.DATABASE_URL}")
        print(f"    - SYNC_DATABASE_URL: {settings.SYNC_DATABASE_URL}")
    except Exception as e:
        errors.append(f"app.config: {e}")
        print(f"  ❌ 失败: {e}")
    
    # 2. 数据库
    print("\n[2/6] 验证数据库模块...")
    try:
        from app.database import Base, engine, async_session_maker, get_db
        print(f"  ✅ app.database 导入成功")
        print(f"    - Base: {Base}")
    except Exception as e:
        errors.append(f"app.database: {e}")
        print(f"  ❌ 失败: {e}")
    
    # 3. 模型
    print("\n[3/6] 验证模型模块...")
    try:
        from app.models import User, Order, OrderItem, AfterSaleRequest, RefundRecord, AuditLog
        print(f"  ✅ app.models 导入成功")
        print(f"    - User, Order, OrderItem")
        print(f"    - AfterSaleRequest, RefundRecord, AuditLog")
    except Exception as e:
        errors.append(f"app.models: {e}")
        print(f"  ❌ 失败: {e}")
    
    # 4. 核心组件
    print("\n[4/6] 验证核心组件...")
    try:
        from app.core import validate_transition, InvalidStateTransitionError
        print(f"  ✅ app.core 导入成功")
        print(f"    - validate_transition, InvalidStateTransitionError")
    except Exception as e:
        errors.append(f"app.core: {e}")
        print(f"  ❌ 失败: {e}")
    
    # 5. 认证
    print("\n[5/6] 验证认证模块...")
    try:
        from app.auth import (
            verify_password, get_password_hash, create_access_token,
            get_current_user, get_current_customer,
            get_current_customer_service, get_current_warehouse,
        )
        print(f"  ✅ app.auth 导入成功")
    except Exception as e:
        errors.append(f"app.auth: {e}")
        print(f"  ❌ 失败: {e}")
    
    # 6. Providers
    print("\n[6/6] 验证 Providers...")
    try:
        from app.providers import (
            MockPaymentProvider, MockLogisticsProvider, MockWarehouseProvider,
            get_payment_provider, get_logistics_provider, get_warehouse_provider,
        )
        print(f"  ✅ app.providers 导入成功")
    except Exception as e:
        errors.append(f"app.providers: {e}")
        print(f"  ❌ 失败: {e}")
    
    # 测试 FastAPI 应用
    print("\n" + "=" * 60)
    print("验证 FastAPI 应用...")
    print("=" * 60)
    
    try:
        from app.main import app
        print(f"  ✅ app.main.app 导入成功")
        print(f"    - 标题: {app.title}")
        print(f"    - 路由数量: {len(app.routes)}")
    except Exception as e:
        errors.append(f"app.main: {e}")
        print(f"  ❌ 失败: {e}")
    
    # 测试 Alembic
    print("\n" + "=" * 60)
    print("验证 Alembic 迁移配置...")
    print("=" * 60)
    
    try:
        from alembic.config import Config
        from alembic import command
        
        config_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "alembic.ini"
        )
        
        if os.path.exists(config_path):
            print(f"  ✅ alembic.ini 存在: {config_path}")
            config = Config(config_path)
            
            # 检查迁移目录
            script_location = config.get_main_option("script_location")
            if script_location:
                migrations_path = os.path.join(
                    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    script_location
                )
                if os.path.exists(migrations_path):
                    print(f"  ✅ migrations 目录存在")
                    
                    versions_path = os.path.join(migrations_path, "versions")
                    if os.path.exists(versions_path):
                        version_files = [f for f in os.listdir(versions_path) if f.endswith(".py") and f != "__init__.py"]
                        print(f"  ✅ 迁移版本文件: {len(version_files)} 个")
                        for f in version_files:
                            print(f"    - {f}")
                    else:
                        print(f"  ⚠️ versions 目录不存在")
                else:
                    print(f"  ⚠️ migrations 目录不存在")
            else:
                print(f"  ⚠️ 未配置 script_location")
        else:
            print(f"  ❌ alembic.ini 不存在: {config_path}")
            
    except Exception as e:
        errors.append(f"Alembic 配置: {e}")
        print(f"  ❌ 失败: {e}")
    
    # 总结
    print("\n" + "=" * 60)
    print("总结")
    print("=" * 60)
    
    if errors:
        print(f"\n❌ 发现 {len(errors)} 个错误:")
        for i, err in enumerate(errors, 1):
            print(f"  {i}. {err}")
        return False
    else:
        print("\n✅ 所有模块导入验证通过！")
        print("\n可以执行以下命令启动项目:")
        print("  1. docker build -t after-sales-refund-return-logistics-system .")
        print("  2. docker run --rm -p 8000:8000 after-sales-refund-return-logistics-system")
        print("  3. 访问 http://localhost:8000/docs")
        return True


if __name__ == "__main__":
    success = verify_imports()
    sys.exit(0 if success else 1)
