from pydantic import BaseModel
from datetime import datetime
import uuid
from app.schemas.user import UserPublic

class MessageCreate(BaseModel):
    """
    Schema for creating a new message. Only the content is needed from the user.
    """
    content: str

class MessageUpdate(BaseModel):
    content: str

class MessagePublic(BaseModel):
    """
    Schema for representing a message in API responses. Includes sender info.
    """
    id: uuid.UUID
    content: str
    sender_id: uuid.UUID
    room_id: uuid.UUID
    created_at: datetime
    sender: UserPublic

    class Config:
        from_attributes = True
