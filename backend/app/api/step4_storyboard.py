"""
Step 4 API endpoints: Storyboard Generation and Editing.
Handles LLM-based storyboard generation and manual editing.
"""

import logging
import json
from pathlib import Path
from fastapi import APIRouter, HTTPException, UploadFile, File
from typing import List, Optional

from app.models.project import Storyboard, StoryboardItem
from app.core.llm_client import create_llm_client, StoryOptimizer
from app.config import config
from app.api.projects import projects_db
from app.utils.file_utils import save_uploaded_file

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/generate-storyboard")
async def generate_storyboard(
    project_id: str,
    num_pages: int = 30
) -> Storyboard:
    """
    Generate storyboard using LLM.
    
    Args:
        project_id: Project identifier
        num_pages: Number of pages to generate
        
    Returns:
        Generated storyboard
    """
    try:
        # Validate project exists
        if project_id not in projects_db:
            raise HTTPException(status_code=404, detail="Project not found")
        
        project = projects_db[project_id]
        
        if not project.story_bible:
            raise HTTPException(status_code=400, detail="Story bible not found. Complete step 1 first.")
        
        if not project.trigger_word:
            raise HTTPException(status_code=400, detail="Trigger word not set")
        
        # Get LLM configuration
        llm_config = config.get_llm_config()
        provider = llm_config.get("provider", "gemini")
        
        # Create LLM client
        if provider == "gemini":
            gemini_config = llm_config.get("gemini", {})
            llm_client = create_llm_client(
                provider,
                api_key=gemini_config.get("api_key", ""),
                model=gemini_config.get("model", "gemini-pro")
            )
        elif provider == "openai":
            openai_config = llm_config.get("openai", {})
            llm_client = create_llm_client(
                provider,
                api_key=openai_config.get("api_key", ""),
                model=openai_config.get("model", "gpt-4"),
                base_url=openai_config.get("base_url", "https://api.openai.com/v1")
            )
        else:
            raise ValueError(f"Unsupported LLM provider: {provider}")
        
        # Generate storyboard
        optimizer = StoryOptimizer(llm_client)
        storyboard_data = optimizer.generate_storyboard(
            story_bible=project.story_bible,
            trigger_word=project.trigger_word,
            num_pages=num_pages
        )
        
        # Convert to StoryboardItem objects
        items = []
        for item_data in storyboard_data:
            items.append(StoryboardItem(
                page=item_data.get("page", len(items) + 1),
                shot_type=item_data.get("shot_type", "medium"),
                prompt=item_data.get("prompt", ""),
                dialogue=item_data.get("dialogue"),
                seed=None
            ))
        
        # Create storyboard object
        storyboard = Storyboard(
            project_id=project_id,
            items=items
        )
        
        # Save storyboard to file
        storage_config = config.get_storage_config()
        project_dir = Path(storage_config.get("base_path", "user_projects")) / project_id
        storyboard_dir = project_dir / "storyboard"
        storyboard_file = storyboard_dir / "storyboard.json"
        
        with open(storyboard_file, 'w', encoding='utf-8') as f:
            json.dump(storyboard.dict(), f, indent=2, ensure_ascii=False)
        
        # Update project status
        project.status = "production"
        
        logger.info(f"Generated storyboard for project: {project_id}")
        return storyboard
    
    except Exception as e:
        logger.error(f"Error generating storyboard: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/storyboard/{project_id}", response_model=Storyboard)
async def get_storyboard(project_id: str) -> Storyboard:
    """
    Get storyboard for a project.
    
    Args:
        project_id: Project identifier
        
    Returns:
        Storyboard object
        
    Raises:
        HTTPException: If storyboard not found
    """
    try:
        if project_id not in projects_db:
            raise HTTPException(status_code=404, detail="Project not found")
        
        storage_config = config.get_storage_config()
        project_dir = Path(storage_config.get("base_path", "user_projects")) / project_id
        storyboard_file = project_dir / "storyboard" / "storyboard.json"
        
        if not storyboard_file.exists():
            raise HTTPException(status_code=404, detail="Storyboard not found")
        
        with open(storyboard_file, 'r', encoding='utf-8') as f:
            storyboard_data = json.load(f)
        
        return Storyboard(**storyboard_data)
    
    except Exception as e:
        logger.error(f"Error getting storyboard: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/storyboard/{project_id}")
async def update_storyboard(
    project_id: str,
    storyboard: Storyboard
) -> Storyboard:
    """
    Update storyboard.
    
    Args:
        project_id: Project identifier
        storyboard: Updated storyboard object
        
    Returns:
        Updated storyboard
    """
    try:
        if project_id not in projects_db:
            raise HTTPException(status_code=404, detail="Project not found")
        
        # Save updated storyboard
        storage_config = config.get_storage_config()
        project_dir = Path(storage_config.get("base_path", "user_projects")) / project_id
        storyboard_file = project_dir / "storyboard" / "storyboard.json"
        
        with open(storyboard_file, 'w', encoding='utf-8') as f:
            json.dump(storyboard.dict(), f, indent=2, ensure_ascii=False)
        
        logger.info(f"Updated storyboard for project: {project_id}")
        return storyboard
    
    except Exception as e:
        logger.error(f"Error updating storyboard: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/upload-control-image/{project_id}/{page}")
async def upload_control_image(
    project_id: str,
    page: int,
    image: UploadFile = File(...)
) -> dict:
    """
    Upload control image (sketch/pose) for a storyboard frame.
    
    Args:
        project_id: Project identifier
        page: Page number
        image: Control image file
        
    Returns:
        Upload result with image path
    """
    try:
        if project_id not in projects_db:
            raise HTTPException(status_code=404, detail="Project not found")
        
        # Load storyboard
        storage_config = config.get_storage_config()
        project_dir = Path(storage_config.get("base_path", "user_projects")) / project_id
        storyboard_file = project_dir / "storyboard" / "storyboard.json"
        
        if not storyboard_file.exists():
            raise HTTPException(status_code=404, detail="Storyboard not found")
        
        with open(storyboard_file, 'r', encoding='utf-8') as f:
            storyboard_data = json.load(f)
        
        storyboard = Storyboard(**storyboard_data)
        
        # Find item and update
        item = next((item for item in storyboard.items if item.page == page), None)
        if not item:
            raise HTTPException(status_code=404, detail=f"Page {page} not found in storyboard")
        
        # Save image
        image_content = await image.read()
        control_dir = project_dir / "storyboard" / "controls"
        control_dir.mkdir(parents=True, exist_ok=True)
        
        image_path = save_uploaded_file(
            image_content,
            control_dir,
            filename=f"control_{page}.png"
        )
        
        item.control_image_path = str(image_path)
        
        # Save updated storyboard
        with open(storyboard_file, 'w', encoding='utf-8') as f:
            json.dump(storyboard.dict(), f, indent=2, ensure_ascii=False)
        
        return {
            "message": "Control image uploaded",
            "image_path": str(image_path),
            "page": page
        }
    
    except Exception as e:
        logger.error(f"Error uploading control image: {e}")
        raise HTTPException(status_code=500, detail=str(e))
