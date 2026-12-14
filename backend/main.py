from contextlib import asynccontextmanager
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.core.config import settings
from app.core.logging import logger
from app.core import database
from app.core.init_db import seed_initial_data
from app.api.router import api_router
from app.websocket.manager import ws_manager


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler for startup and shutdown procedures."""
    logger.info("Initializing Smart City Safety Platform backend...")
    # Initialize DB & Seed Data
    await database.init_db_tables()
    async with database.AsyncSessionLocal() as session:
        await seed_initial_data(session)
    logger.info("Database and initial configuration successfully loaded.")
    yield
    logger.info("Shutting down backend services...")


app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    docs_url=f"{settings.API_V1_STR}/docs",
    redoc_url=f"{settings.API_V1_STR}/redoc",
    lifespan=lifespan
)

# Set CORS Policy
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount Local Host File Storage for static serving (evidence images, heatmaps, clips)
app.mount("/storage", StaticFiles(directory=settings.STORAGE_BASE_DIR), name="storage")

# Include API Routes
app.include_router(api_router, prefix=settings.API_V1_STR)


@app.get("/health")
async def health_check():
    """Health check endpoint for host deployment monitoring."""
    return {
        "status": "healthy",
        "system": settings.PROJECT_NAME,
        "database": "postgresql",
        "storage": settings.STORAGE_BASE_DIR
    }


@app.websocket("/ws/v1/live")
async def websocket_live_feed(websocket: WebSocket):
    """WebSocket endpoint for real-time safety alerts and stream updates."""
    await ws_manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            # Echo back ping or process message if needed
            await ws_manager.send_personal_message({"status": "received", "data": data}, websocket)
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
