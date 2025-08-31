from fastapi import WebSocket
from typing import Dict, List
import uuid
import json

class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[uuid.UUID, List[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, room_id: uuid.UUID):
        # await websocket.accept()
        if room_id not in self.active_connections:
            self.active_connections[room_id] = []
        self.active_connections[room_id].append(websocket)

    def disconnect(self, websocket: WebSocket, room_id: uuid.UUID):
        if room_id in self.active_connections:
            self.active_connections[room_id].remove(websocket)
            if not self.active_connections[room_id]:
                del self.active_connections[room_id]

    async def broadcast(self, room_id: uuid.UUID, message_data: dict):
        if room_id in self.active_connections:
            message_str = json.dumps(message_data, default=str)
            for connection in self.active_connections[room_id]:
                await connection.send_text(message_str)

manager = ConnectionManager()