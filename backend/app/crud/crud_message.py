from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from app.models.message import Message
from app.models.user import User
from app.schemas.message import MessageCreate,MessageUpdate
import uuid
from typing import List

class CRUDMessage:
    async def get(self, db: AsyncSession, *, id: uuid.UUID) -> Message | None:
        # Helper function to get a single message by its ID
        return await db.get(Message, id)

    async def create(self, db: AsyncSession, *, obj_in: MessageCreate, sender: User, room_id: uuid.UUID) -> Message:
        """
        Create a new message and save it to the database.
        """
        db_obj = Message(
            content=obj_in.content,
            sender_id=sender.id,
            room_id=room_id
        )
        db.add(db_obj)
        await db.flush()
        await db.refresh(db_obj)
        # Eagerly load the sender relationship so it's available for the response
        await db.refresh(db_obj, attribute_names=['sender'])
        return db_obj

    async def get_multi_by_room(
        self, db: AsyncSession, *, room_id: uuid.UUID, skip: int = 0, limit: int = 100
    ) -> List[Message]:
        """
        Retrieve a list of messages for a specific room, ordered by creation time.
        """
        statement = (
            select(Message)
            .where(Message.room_id == room_id)
            .order_by(Message.created_at.asc())
            .offset(skip)
            .limit(limit)
            .options(selectinload(Message.sender)) # Eagerly load sender info to avoid extra queries
        )
        result = await db.execute(statement)
        return list(result.scalars().all())

    async def update(self, db: AsyncSession, *, db_obj: Message, obj_in: MessageUpdate) -> Message:
        db_obj.content = obj_in.content
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj, ["sender"])
        return db_obj

    async def remove(self, db: AsyncSession, *, id: uuid.UUID) -> Message | None:
        obj = await db.get(Message, id)
        if obj:
            await db.delete(obj)
            await db.commit()
        return obj

crud_message = CRUDMessage()