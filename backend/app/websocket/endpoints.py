from fastapi import APIRouter, WebSocket, Depends, WebSocketDisconnect, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db_session
from app.api.deps import get_current_user_from_ws
from app.websocket.connection_manager import manager
import uuid

router = APIRouter()

@router.websocket("/ws/{room_id}")
async def websocket_endpoint(
    websocket: WebSocket,
    room_id: uuid.UUID,
    db: AsyncSession = Depends(get_db_session),
):
    print("\n--- New WebSocket connection attempt ---")
    print(f"Room ID: {room_id}")
    
    # Accept the WebSocket connection first
    await websocket.accept()
    
    # Extract token from query parameters
    token = websocket.query_params.get("token")
    if not token:
        print("❌ ERROR: No token provided in query parameters")
        await websocket.close(code=1008)  # Policy Violation
        return
    
    print(f"Token received: {token[:30]}...")  # Print first 30 chars of token

    user = None
    try:
        # --- Step A: Authenticate the user ---
        print("Attempting to authenticate user...")
        user = await get_current_user_from_ws(token=token, db=db)
        print(f"✅ SUCCESS: User authenticated: {user.email}")
        
    except HTTPException as e:
        print(f"❌ ERROR: Authentication failed. Detail: {e.detail}")
        # Close the connection with a specific code if auth fails
        await websocket.close(code=1008)  # 1008 = Policy Violation
        return  # Stop further execution
        
    except Exception as e:
        print(f"❌ ERROR: An unexpected error occurred during authentication: {e}")
        await websocket.close(code=1011)  # 1011 = Internal Error
        return

    # --- Step B: Connect to the room manager ---
    print("Connecting user to the room manager...")
    await manager.connect(websocket, room_id)
    print(f"✅ SUCCESS: User {user.email} connected to room {room_id}")

    try:
        # --- Step C: Listen for messages ---
        while True:
            # This is a keep-alive loop. We're just waiting for the client to disconnect.
            await websocket.receive_text()
            
    except WebSocketDisconnect:
        print(f"INFO: User {user.email} disconnected from room {room_id}.")
        manager.disconnect(websocket, room_id)
    except Exception as e:
        print(f"❌ ERROR: An unexpected error occurred in the connection loop: {e}")
        manager.disconnect(websocket, room_id)