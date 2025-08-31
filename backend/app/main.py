from fastapi import FastAPI
from app.api.routers import auth,users,rooms
from app.websocket.endpoints import router as websocket_router
from app.core.database import engine, Base
app = FastAPI(
    title="Chat App API",
    description="Backend for a real-time chat application.",
    version="0.1.0"
)

@app.on_event("startup")
async def on_startup():
    """
    This function runs when the application starts.
    It connects to the database and creates all the tables
    if they don't exist already.
    """
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

# Include the authentication router
app.include_router(auth.router, prefix="/api/v1/auth", tags=["auth"])
app.include_router(users.router, prefix="/api/v1/users", tags=["users"])
app.include_router(rooms.router, prefix="/api/v1/rooms", tags=["rooms"])
app.include_router(websocket_router, tags=["websocket"])

@app.get("/", tags=["Root"])
async def read_root():
    """A simple endpoint to check if the API is running."""
    return {"message": "Welcome to the Chat App API"}