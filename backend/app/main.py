"""
FastAPI main application entry point.
Sets up the API server, routes, and middleware.
"""

import logging
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path

from app.config import config
from app.api import projects, step1_setup, step2_assets, step3_training, step4_storyboard, step5_production
from app.utils.websocket_manager import websocket_manager

# Configure logging
log_config = config.get('logging', {})
log_level = log_config.get('level', 'INFO')
log_file = log_config.get('file', 'logs/mgen.log')

# Ensure log directory exists
from pathlib import Path
Path(log_file).parent.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=getattr(logging, log_level),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Manhua Generator API",
    description="Automated manga production workflow API",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routers
app.include_router(projects.router, prefix="/api/projects", tags=["projects"])
app.include_router(step1_setup.router, prefix="/api/step1", tags=["step1"])
app.include_router(step2_assets.router, prefix="/api/step2", tags=["step2"])
app.include_router(step3_training.router, prefix="/api/step3", tags=["step3"])
app.include_router(step4_storyboard.router, prefix="/api/step4", tags=["step4"])
app.include_router(step5_production.router, prefix="/api/step5", tags=["step5"])


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "name": "Manhua Generator API",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


@app.websocket("/ws/{project_id}")
async def websocket_endpoint(websocket: WebSocket, project_id: str):
    """
    WebSocket endpoint for real-time updates.
    
    Args:
        websocket: WebSocket connection
        project_id: Project identifier
    """
    await websocket_manager.connect(websocket, project_id)
    try:
        while True:
            # Keep connection alive and handle incoming messages
            data = await websocket.receive_text()
            # Echo back or handle client messages
            await websocket_manager.send_personal_message(
                {"type": "echo", "message": data},
                websocket
            )
    except WebSocketDisconnect:
        websocket_manager.disconnect(websocket, project_id)
        logger.info(f"WebSocket disconnected for project: {project_id}")


# Mount static files if needed
static_dir = Path(__file__).parent.parent.parent / "frontend" / "dist"
if static_dir.exists():
    app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")


if __name__ == "__main__":
    import uvicorn
    
    server_config = config.get_server_config()
    uvicorn.run(
        "app.main:app",
        host=server_config.get("host", "0.0.0.0"),
        port=server_config.get("port", 11000),
        reload=server_config.get("debug", False)
    )
