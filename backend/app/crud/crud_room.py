from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from app.models.room import Room, RoomMember
from app.models.user import User
from app.schemas.room import RoomCreate
import uuid

class CRUDRoom:
    async def get(self, db: AsyncSession, *, id: uuid.UUID) -> Room | None:
        return await db.get(Room, id)

    async def create(self, db: AsyncSession, *, obj_in: RoomCreate, owner: User) -> Room:
        db_obj = Room(name=obj_in.name, description=obj_in.description)
        db.add(db_obj)
        await db.flush()

        # Add owner as the first member
        member_obj = RoomMember(user_id=owner.id, room_id=db_obj.id)
        db.add(member_obj)
        await db.flush()

        await db.refresh(db_obj)
        return db_obj

    async def get_user_rooms(self, db: AsyncSession, *, user_id: uuid.UUID) :
        statement = (
            select(Room)
            .join(Room.members)
            .where(RoomMember.user_id == user_id)
            .options(selectinload(Room.members).selectinload(RoomMember.user))
        )
        result = await db.execute(statement)
        return result.scalars().unique().all()


    async def add_member(self, db: AsyncSession, *, room: Room, user: User) -> RoomMember:
        member_obj = RoomMember(user_id=user.id, room_id=room.id)
        db.add(member_obj)
        await db.flush()
        await db.refresh(member_obj)
        return member_obj
    
    async def is_member(self, db: AsyncSession, *, room_id: uuid.UUID, user_id: uuid.UUID) -> bool:
        statement = select(RoomMember).where(RoomMember.room_id == room_id, RoomMember.user_id == user_id)
        result = await db.execute(statement)
        return result.scalars().first() is not None


crud_room = CRUDRoom()
