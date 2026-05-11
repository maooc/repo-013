"""initial tables

Revision ID: 001
Revises: 
Create Date: 2026-05-02 00:00:00.000000

"""
import uuid
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID


revision = '001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        'users',
        sa.Column('id', UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        sa.Column('username', sa.String(50), nullable=False, unique=True),
        sa.Column('email', sa.String(100), nullable=True, unique=True),
        sa.Column('hashed_password', sa.String(255), nullable=False),
        sa.Column('role', sa.String(20), nullable=False, default='customer'),
        sa.Column('is_active', sa.Boolean(), nullable=False, default=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(), nullable=False, default=sa.func.now(), onupdate=sa.func.now()),
    )
    op.create_index(op.f('ix_users_username'), 'users', ['username'], unique=True)
    
    op.create_table(
        'orders',
        sa.Column('id', UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        sa.Column('order_no', sa.String(32), nullable=False, unique=True),
        sa.Column('user_id', UUID(as_uuid=True), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('status', sa.String(20), nullable=False, default='pending'),
        sa.Column('total_amount', sa.Numeric(12, 2), nullable=False, default='0.00'),
        sa.Column('paid_amount', sa.Numeric(12, 2), nullable=False, default='0.00'),
        sa.Column('refunded_amount', sa.Numeric(12, 2), nullable=False, default='0.00'),
        sa.Column('shipping_address', sa.Text(), nullable=True),
        sa.Column('remark', sa.Text(), nullable=True),
        sa.Column('paid_at', sa.DateTime(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(), nullable=False, default=sa.func.now(), onupdate=sa.func.now()),
    )
    op.create_index(op.f('ix_orders_order_no'), 'orders', ['order_no'], unique=True)
    op.create_index(op.f('ix_orders_user_id'), 'orders', ['user_id'])
    
    op.create_table(
        'order_items',
        sa.Column('id', UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        sa.Column('order_id', UUID(as_uuid=True), sa.ForeignKey('orders.id'), nullable=False),
        sa.Column('product_id', UUID(as_uuid=True), nullable=False),
        sa.Column('product_name', sa.String(255), nullable=False),
        sa.Column('product_sku', sa.String(100), nullable=True),
        sa.Column('product_image', sa.String(500), nullable=True),
        sa.Column('quantity', sa.Integer(), nullable=False, default=1),
        sa.Column('unit_price', sa.Numeric(12, 2), nullable=False, default='0.00'),
        sa.Column('total_amount', sa.Numeric(12, 2), nullable=False, default='0.00'),
        sa.Column('size', sa.String(20), nullable=True),
        sa.Column('color', sa.String(50), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, default=sa.func.now()),
    )
    op.create_index(op.f('ix_order_items_order_id'), 'order_items', ['order_id'])
    
    op.create_table(
        'after_sale_requests',
        sa.Column('id', UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        sa.Column('request_no', sa.String(32), nullable=False, unique=True),
        sa.Column('order_id', UUID(as_uuid=True), sa.ForeignKey('orders.id'), nullable=False),
        sa.Column('user_id', UUID(as_uuid=True), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('type', sa.String(20), nullable=False, default='return_refund'),
        sa.Column('status', sa.String(20), nullable=False, default='requested'),
        sa.Column('refund_amount', sa.Numeric(12, 2), nullable=False, default='0.00'),
        sa.Column('reason', sa.String(500), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('evidence_images', sa.Text(), nullable=True),
        sa.Column('return_tracking_no', sa.String(100), nullable=True),
        sa.Column('return_company', sa.String(100), nullable=True),
        sa.Column('cs_operator_id', UUID(as_uuid=True), sa.ForeignKey('users.id'), nullable=True),
        sa.Column('cs_remark', sa.Text(), nullable=True),
        sa.Column('warehouse_operator_id', UUID(as_uuid=True), sa.ForeignKey('users.id'), nullable=True),
        sa.Column('warehouse_remark', sa.Text(), nullable=True),
        sa.Column('refund_request_no', sa.String(32), nullable=True, unique=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(), nullable=False, default=sa.func.now(), onupdate=sa.func.now()),
    )
    op.create_index(op.f('ix_after_sale_requests_request_no'), 'after_sale_requests', ['request_no'], unique=True)
    op.create_index(op.f('ix_after_sale_requests_order_id'), 'after_sale_requests', ['order_id'])
    op.create_index(op.f('ix_after_sale_requests_user_id'), 'after_sale_requests', ['user_id'])
    
    op.create_table(
        'refund_records',
        sa.Column('id', UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        sa.Column('refund_no', sa.String(32), nullable=False, unique=True),
        sa.Column('after_sale_id', UUID(as_uuid=True), sa.ForeignKey('after_sale_requests.id'), nullable=False),
        sa.Column('order_id', UUID(as_uuid=True), sa.ForeignKey('orders.id'), nullable=False),
        sa.Column('user_id', UUID(as_uuid=True), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('refund_request_no', sa.String(32), nullable=False, unique=True),
        sa.Column('amount', sa.Numeric(12, 2), nullable=False, default='0.00'),
        sa.Column('status', sa.String(20), nullable=False, default='pending'),
        sa.Column('payment_method', sa.String(50), nullable=True),
        sa.Column('payment_trade_no', sa.String(100), nullable=True),
        sa.Column('operator_id', UUID(as_uuid=True), sa.ForeignKey('users.id'), nullable=True),
        sa.Column('remark', sa.Text(), nullable=True),
        sa.Column('mock_response', sa.Text(), nullable=True),
        sa.Column('processed_at', sa.DateTime(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, default=sa.func.now()),
    )
    op.create_index(op.f('ix_refund_records_refund_no'), 'refund_records', ['refund_no'], unique=True)
    op.create_index(op.f('ix_refund_records_refund_request_no'), 'refund_records', ['refund_request_no'], unique=True)
    op.create_index(op.f('ix_refund_records_after_sale_id'), 'refund_records', ['after_sale_id'])
    op.create_index(op.f('ix_refund_records_order_id'), 'refund_records', ['order_id'])
    op.create_index(op.f('ix_refund_records_user_id'), 'refund_records', ['user_id'])
    
    op.create_table(
        'audit_logs',
        sa.Column('id', UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        sa.Column('action', sa.String(50), nullable=False),
        sa.Column('operator_id', UUID(as_uuid=True), sa.ForeignKey('users.id'), nullable=True),
        sa.Column('operator_name', sa.String(100), nullable=True),
        sa.Column('operator_role', sa.String(50), nullable=True),
        sa.Column('target_type', sa.String(50), nullable=True),
        sa.Column('target_id', UUID(as_uuid=True), nullable=True),
        sa.Column('old_status', sa.String(50), nullable=True),
        sa.Column('new_status', sa.String(50), nullable=True),
        sa.Column('detail', sa.Text(), nullable=True),
        sa.Column('ip_address', sa.String(50), nullable=True),
        sa.Column('user_agent', sa.String(500), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, default=sa.func.now()),
    )
    op.create_index(op.f('ix_audit_logs_action'), 'audit_logs', ['action'])
    op.create_index(op.f('ix_audit_logs_operator_id'), 'audit_logs', ['operator_id'])
    op.create_index(op.f('ix_audit_logs_target_id'), 'audit_logs', ['target_id'])
    op.create_index(op.f('ix_audit_logs_created_at'), 'audit_logs', ['created_at'])


def downgrade() -> None:
    op.drop_index(op.f('ix_audit_logs_created_at'), table_name='audit_logs')
    op.drop_index(op.f('ix_audit_logs_target_id'), table_name='audit_logs')
    op.drop_index(op.f('ix_audit_logs_operator_id'), table_name='audit_logs')
    op.drop_index(op.f('ix_audit_logs_action'), table_name='audit_logs')
    op.drop_table('audit_logs')
    
    op.drop_index(op.f('ix_refund_records_user_id'), table_name='refund_records')
    op.drop_index(op.f('ix_refund_records_order_id'), table_name='refund_records')
    op.drop_index(op.f('ix_refund_records_after_sale_id'), table_name='refund_records')
    op.drop_index(op.f('ix_refund_records_refund_request_no'), table_name='refund_records')
    op.drop_index(op.f('ix_refund_records_refund_no'), table_name='refund_records')
    op.drop_table('refund_records')
    
    op.drop_index(op.f('ix_after_sale_requests_user_id'), table_name='after_sale_requests')
    op.drop_index(op.f('ix_after_sale_requests_order_id'), table_name='after_sale_requests')
    op.drop_index(op.f('ix_after_sale_requests_request_no'), table_name='after_sale_requests')
    op.drop_table('after_sale_requests')
    
    op.drop_index(op.f('ix_order_items_order_id'), table_name='order_items')
    op.drop_table('order_items')
    
    op.drop_index(op.f('ix_orders_user_id'), table_name='orders')
    op.drop_index(op.f('ix_orders_order_no'), table_name='orders')
    op.drop_table('orders')
    
    op.drop_index(op.f('ix_users_username'), table_name='users')
    op.drop_table('users')
