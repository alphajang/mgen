"""
WebSocket manager for real-time communication.
Handles WebSocket connections for progress updates and logs.
"""

import json
import logging
from typing import Dict, Set, Callable, Optional
from fastapi import WebSocket, WebSocketDisconnect

logger = logging.getLogger(__name__)


class WebSocketManager:
    """
    Manages WebSocket connections for real-time updates.
    Supports broadcasting messages to all connected clients.
    """
    
    def __init__(self):
        """Initialize WebSocket manager."""
        self.active_connections: Set[WebSocket] = set()
        self.project_connections: Dict[str, Set[WebSocket]] = {}
    
    async def connect(self, websocket: WebSocket, project_id: Optional[str] = None) -> None:
        """
        Accept new WebSocket connection.
        
        Args:
            websocket: WebSocket connection
            project_id: Optional project ID for project-specific connections
        """
        await websocket.accept()
        self.active_connections.add(websocket)
        
        if project_id:
            if project_id not in self.project_connections:
                self.project_connections[project_id] = set()
            self.project_connections[project_id].add(websocket)
        
        logger.info(f"WebSocket connected (project: {project_id or 'global'})")
    
    def disconnect(self, websocket: WebSocket, project_id: Optional[str] = None) -> None:
        """
        Remove WebSocket connection.
        
        Args:
            websocket: WebSocket connection
            project_id: Optional project ID
        """
        self.active_connections.discard(websocket)
        
        if project_id and project_id in self.project_connections:
            self.project_connections[project_id].discard(websocket)
            if not self.project_connections[project_id]:
                del self.project_connections[project_id]
        
        logger.info(f"WebSocket disconnected (project: {project_id or 'global'})")
    
    async def send_personal_message(self, message: dict, websocket: WebSocket) -> None:
        """
        Send message to specific WebSocket connection.
        
        Args:
            message: Message dictionary
            websocket: Target WebSocket connection
        """
        try:
            await websocket.send_json(message)
        except Exception as e:
            logger.error(f"Error sending personal message: {e}")
            self.disconnect(websocket)
    
    async def broadcast(self, message: dict, project_id: Optional[str] = None) -> None:
        """
        Broadcast message to all connections (or project-specific).
        
        Args:
            message: Message dictionary
            project_id: Optional project ID to limit broadcast scope
        """
        connections = self.active_connections
        if project_id and project_id in self.project_connections:
            connections = self.project_connections[project_id]
        
        disconnected = set()
        for connection in connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.warning(f"Error broadcasting to connection: {e}")
                disconnected.add(connection)
        
        # Clean up disconnected connections
        for connection in disconnected:
            self.disconnect(connection, project_id)
    
    async def send_progress(
        self,
        project_id: str,
        step: str,
        progress: int,
        total: int,
        message: Optional[str] = None
    ) -> None:
        """
        Send progress update.
        
        Args:
            project_id: Project identifier
            step: Current step name
            progress: Current progress value
            total: Total value
            message: Optional status message
        """
        await self.broadcast({
            "type": "progress",
            "project_id": project_id,
            "step": step,
            "progress": progress,
            "total": total,
            "percentage": int((progress / total * 100)) if total > 0 else 0,
            "message": message
        }, project_id=project_id)
    
    async def send_log(self, project_id: str, level: str, message: str) -> None:
        """
        Send log message.
        
        Args:
            project_id: Project identifier
            level: Log level (info, warning, error)
            message: Log message
        """
        await self.broadcast({
            "type": "log",
            "project_id": project_id,
            "level": level,
            "message": message
        }, project_id=project_id)


# Global WebSocket manager instance
websocket_manager = WebSocketManager()
