
from pydantic import BaseModel
import uuid
from typing import List
from datetime import datetime
from app.schemas.user import UserPublic

class RoomCreate(BaseModel):
    name: str
    description: str | None = None

class RoomPublic(BaseModel):
    id: uuid.UUID
    name: str
    description: str | None = None

    class Config:
        from_attributes = True


class RoomMemberWithUser(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    room_id: uuid.UUID
    user: "UserPublic"

    class Config:
        from_attributes = True

# class RoomWithMembers(RoomPublic):
#     members: List["RoomMemberWithUser"] = []

class RoomWithMembersAndUser(BaseModel):
    id: uuid.UUID
    name: str
    description: str | None = None
    members: List["RoomMemberWithUser"] = []

    class Config:
        from_attributes = True


# RoomWithMembers.model_rebuild()
RoomPublic.model_rebuild()
