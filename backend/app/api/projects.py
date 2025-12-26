"""
Project management API endpoints.
Handles project creation, listing, and status management.
"""

import logging
from fastapi import APIRouter, HTTPException, UploadFile, File
from typing import List
from pathlib import Path

from app.models.project import Project, ProjectCreate
from app.utils.file_utils import create_project_directory, generate_project_id, save_uploaded_file
from app.config import config

logger = logging.getLogger(__name__)

router = APIRouter()

# In-memory project storage (in production, use database)
projects_db: dict[str, Project] = {}


@router.post("/", response_model=Project)
async def create_project(
    name: str,
    description: str,
    background: str,
    reference_image: UploadFile = File(...)
) -> Project:
    """
    Create a new project.
    
    Args:
        name: Project name
        description: Project description
        background: Story background
        reference_image: Reference image file
        
    Returns:
        Created project object
    """
    try:
        # Generate project ID
        project_id = generate_project_id()
        
        # Create project directory
        storage_config = config.get_storage_config()
        base_path = storage_config.get("base_path", "user_projects")
        project_dir = create_project_directory(project_id, base_path)
        
        # Save reference image
        image_content = await reference_image.read()
        image_path = save_uploaded_file(
            image_content,
            project_dir / "assets_raw",
            filename=reference_image.filename
        )
        
        # Create project object
        project = Project(
            id=project_id,
            name=name,
            description=description,
            background=background,
            reference_image_path=str(image_path),
            status="setup"
        )
        
        # Store project
        projects_db[project_id] = project
        
        logger.info(f"Created project: {project_id}")
        return project
    
    except Exception as e:
        logger.error(f"Error creating project: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/", response_model=List[Project])
async def list_projects() -> List[Project]:
    """
    List all projects.
    
    Returns:
        List of project objects
    """
    return list(projects_db.values())


@router.get("/{project_id}", response_model=Project)
async def get_project(project_id: str) -> Project:
    """
    Get project by ID.
    
    Args:
        project_id: Project identifier
        
    Returns:
        Project object
        
    Raises:
        HTTPException: If project not found
    """
    if project_id not in projects_db:
        raise HTTPException(status_code=404, detail="Project not found")
    
    return projects_db[project_id]


@router.delete("/{project_id}")
async def delete_project(project_id: str) -> dict:
    """
    Delete a project.
    
    Args:
        project_id: Project identifier
        
    Returns:
        Success message
        
    Raises:
        HTTPException: If project not found
    """
    if project_id not in projects_db:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Remove from database
    del projects_db[project_id]
    
    # Optionally delete project directory
    # import shutil
    # storage_config = config.get_storage_config()
    # base_path = storage_config.get("base_path", "user_projects")
    # project_dir = Path(base_path) / project_id
    # if project_dir.exists():
    #     shutil.rmtree(project_dir)
    
    logger.info(f"Deleted project: {project_id}")
    return {"message": "Project deleted successfully"}
