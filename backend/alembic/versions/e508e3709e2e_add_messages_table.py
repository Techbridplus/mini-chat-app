"""add messages table

Revision ID: e508e3709e2e
Revises: 4ef1b0f87dee
Create Date: 2025-08-30 12:26:19.567650

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'e508e3709e2e'
down_revision: Union[str, Sequence[str], None] = '4ef1b0f87dee'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table('messages',
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('sender_id', sa.UUID(), nullable=False),
        sa.Column('room_id', sa.UUID(), nullable=False),
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['room_id'], ['rooms.id'], name=op.f('fk_messages_room_id_rooms')),
        sa.ForeignKeyConstraint(['sender_id'], ['users.id'], name=op.f('fk_messages_sender_id_users')),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_messages'))
    )
    op.create_index(op.f('ix_messages_room_id'), 'messages', ['room_id'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_messages_room_id'), table_name='messages')
    op.drop_table('messages')
