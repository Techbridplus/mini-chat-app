from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_current_user
from app.core.database import get_db_session
from app.models.user import User
from app.schemas.room import RoomCreate, RoomPublic,RoomWithMembersAndUser
from app.crud.crud_room import crud_room
import uuid
from app.websocket.connection_manager import manager
from app.schemas.message import MessageCreate, MessagePublic,MessageUpdate
from app.crud.crud_message import crud_message
from typing import List

router = APIRouter()

@router.post("/", response_model=RoomPublic, status_code=status.HTTP_201_CREATED)
async def create_room(
    *,
    db: AsyncSession = Depends(get_db_session),
    room_in: RoomCreate,
    current_user: User = Depends(get_current_user)
):
    """
    Create new room. The user who creates it becomes the first member.
    """
    room = await crud_room.create(db, obj_in=room_in, owner=current_user)
    return room

@router.get("/",response_model=List[RoomWithMembersAndUser])
async def get_user_rooms(
    *,
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user)
):
    """
    Get list of rooms for the current user.
    """
    rooms = await crud_room.get_user_rooms(db, user_id=current_user.id)
    return rooms


@router.post("/{room_id}/join", response_model=RoomPublic)
async def join_room(
    *,
    db: AsyncSession = Depends(get_db_session),
    room_id: uuid.UUID,
    current_user: User = Depends(get_current_user)
):
    """
    Join a room.
    """
    room = await crud_room.get(db, id=room_id)
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    
    is_member = await crud_room.is_member(db, room_id=room_id, user_id=current_user.id)
    if is_member:
        raise HTTPException(status_code=400, detail="User is already a member of this room")

    await crud_room.add_member(db, room=room, user=current_user)
    return room

@router.post("/{room_id}/messages", response_model=MessagePublic, status_code=status.HTTP_201_CREATED)
async def send_message_in_room(
    *,
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
    room_id: uuid.UUID,
    message_in: MessageCreate,
):
    """
    Send a message to a room. User must be a member.
    The message is saved and then broadcasted to all members via WebSocket.
    """
    is_member = await crud_room.is_member(db=db, room_id=room_id, user_id=current_user.id)
    if not is_member:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You are not a member of this room")
        
    message = await crud_message.create(db=db, obj_in=message_in, sender=current_user, room_id=room_id)
    
    # Broadcast the new message to all connected clients in the room
    # We need to manually serialize the message object to a dictionary
    message_data = MessagePublic.from_orm(message).dict()
    await manager.broadcast(room_id, message_data)
    
    return message

@router.get("/{room_id}/messages", response_model=List[MessagePublic])
async def get_message_history(
    *,
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
    room_id: uuid.UUID,
    skip: int = 0,
    limit: int = 100,
):
    """
    Get the message history for a room. User must be a member.
    """
    is_member = await crud_room.is_member(db=db, room_id=room_id, user_id=current_user.id)
    if not is_member:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You are not a member of this room")

    messages = await crud_message.get_multi_by_room(db=db, room_id=room_id, skip=skip, limit=limit)
    return messages

@router.patch("/{room_id}/messages/{message_id}", response_model=MessagePublic)
async def update_message(
    *,
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
    room_id: uuid.UUID,
    message_id: uuid.UUID,
    message_in: MessageUpdate,
):
    """
    Update a message. Only the original sender can update their message.
    """
    message = await crud_message.get(db=db, id=message_id)
    if not message:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Message not found")
    
    # Authorization check: only the sender can edit the message
    if message.sender_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You do not have permission to edit this message")
        
    updated_message = await crud_message.update(db=db, db_obj=message, obj_in=message_in)
    
    # Broadcast the update event
    broadcast_data = {
        "event": "message_updated",
        "message": MessagePublic.from_orm(updated_message).model_dump()
    }
    await manager.broadcast(room_id, broadcast_data)
    
    return updated_message

@router.delete("/{room_id}/messages/{message_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_message(
    *,
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
    room_id: uuid.UUID,
    message_id: uuid.UUID,
):
    """
    Delete a message. Only the original sender can delete their message.
    """
    message = await crud_message.get(db=db, id=message_id)
    if not message:
        # Even if message doesn't exist, we can return success to be idempotent
        return None
        
    # Authorization check: only the sender can delete the message
    if message.sender_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You do not have permission to delete this message")
        
    await crud_message.remove(db=db, id=message_id)
    
    # Broadcast the delete event
    broadcast_data = {
        "event": "message_deleted",
        "message": {"id": str(message_id), "room_id": str(room_id)}
    }
    await manager.broadcast(room_id, broadcast_data)
    
    return None