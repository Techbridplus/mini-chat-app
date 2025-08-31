from sqlalchemy import String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base, BaseIdMixin, TimestampMixin
from app.models.user import User
from typing import List
import uuid

class Room(Base, BaseIdMixin, TimestampMixin):
    __tablename__ = "rooms"
    name: Mapped[str] = mapped_column(String(255), index=True)
    description: Mapped[str | None]
    members: Mapped[List["RoomMember"]] = relationship(back_populates="room", cascade="all, delete-orphan")
    messages: Mapped[List["Message"]] = relationship(back_populates="room", cascade="all, delete-orphan")

class RoomMember(Base, BaseIdMixin, TimestampMixin):
    __tablename__ = "room_members"
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"))
    room_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("rooms.id"))

    user: Mapped["User"] = relationship(back_populates="rooms")
    room: Mapped["Room"] = relationship(back_populates="members")