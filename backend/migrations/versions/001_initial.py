"""Initial migration - create subscriptions and executions tables

Revision ID: 001_initial
Revises:
Create Date: 2024-01-01 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '001_initial'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    # Create subscriptions table
    op.create_table(
        'subscriptions',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('email', sa.String(255), nullable=False),
        sa.Column('prompt', sa.Text(), nullable=False),
        sa.Column('send_time', sa.Time(), nullable=False),
        sa.Column('timezone', sa.String(50), nullable=False),
        sa.Column('active', sa.Boolean(), default=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.func.now(), onupdate=sa.func.now()),
    )

    op.create_index('idx_subscriptions_active', 'subscriptions', ['active'])
    op.create_index('idx_subscriptions_send_time', 'subscriptions', ['send_time'])

    # Create executions table
    op.create_table(
        'executions',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('subscription_id', sa.String(36), sa.ForeignKey('subscriptions.id', ondelete='CASCADE'), nullable=False),
        sa.Column('scheduled_date', sa.Date(), nullable=False),
        sa.Column('status', sa.String(20), nullable=False, server_default='pending'),
        sa.Column('result', sa.Text()),
        sa.Column('created_at', sa.DateTime(), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.func.now(), onupdate=sa.func.now()),
    )

    op.create_unique_constraint('unique_subscription_date', 'executions', ['subscription_id', 'scheduled_date'])
    op.create_index('idx_executions_status', 'executions', ['status'])
    op.create_index('idx_executions_scheduled_date', 'executions', ['scheduled_date'])


def downgrade():
    op.drop_table('executions')
    op.drop_table('subscriptions')
