"""
Step 5 API endpoints: Batch Production.
Handles ComfyUI integration for batch image generation.
"""

import logging
import json
import asyncio
from pathlib import Path
from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import List, Dict, Any

from app.models.project import ProductionJob
from app.core.comfyui_client import ComfyUIClient
from app.config import config
from app.api.projects import projects_db
from app.utils.file_utils import ensure_directory_exists
from app.utils.websocket_manager import websocket_manager

logger = logging.getLogger(__name__)

router = APIRouter()

# In-memory production jobs (in production, use database)
production_jobs: Dict[str, ProductionJob] = {}


@router.post("/start-production")
async def start_production(
    project_id: str,
    background_tasks: BackgroundTasks
) -> dict:
    """
    Start batch production using ComfyUI.
    
    Args:
        project_id: Project identifier
        background_tasks: FastAPI background tasks
        
    Returns:
        Production job status
    """
    try:
        # Validate project exists
        if project_id not in projects_db:
            raise HTTPException(status_code=404, detail="Project not found")
        
        project = projects_db[project_id]
        
        if not project.lora_model_path:
            raise HTTPException(status_code=400, detail="LoRA model not trained. Complete step 3 first.")
        
        # Load storyboard
        storage_config = config.get_storage_config()
        project_dir = Path(storage_config.get("base_path", "user_projects")) / project_id
        storyboard_file = project_dir / "storyboard" / "storyboard.json"
        
        if not storyboard_file.exists():
            raise HTTPException(status_code=404, detail="Storyboard not found")
        
        with open(storyboard_file, 'r', encoding='utf-8') as f:
            storyboard_data = json.load(f)
        
        from app.models.project import Storyboard
        storyboard = Storyboard(**storyboard_data)
        
        if not storyboard.items:
            raise HTTPException(status_code=400, detail="Storyboard is empty")
        
        # Create production job
        job = ProductionJob(
            project_id=project_id,
            storyboard_id=str(storyboard_file),
            total_frames=len(storyboard.items),
            status="pending"
        )
        
        production_jobs[project_id] = job
        
        # Start background production task
        background_tasks.add_task(
            _production_task,
            project_id,
            storyboard,
            project
        )
        
        return {
            "status": "started",
            "job_id": project_id,
            "total_frames": job.total_frames,
            "message": "Production started"
        }
    
    except Exception as e:
        logger.error(f"Error starting production: {e}")
        raise HTTPException(status_code=500, detail=str(e))


async def _production_task(
    project_id: str,
    storyboard,
    project
):
    """
    Background task for batch production.
    Executes ComfyUI workflow for each storyboard frame.
    
    Args:
        project_id: Project identifier
        storyboard: Storyboard object
        project: Project object
    """
    try:
        await websocket_manager.send_log(project_id, "info", "Starting batch production...")
        
        # Initialize ComfyUI client
        comfyui_config = config.get_comfyui_config()
        client = ComfyUIClient(api_url=comfyui_config.get("api_url", "http://localhost:8188"))
        
        # Check connection
        if not client.check_connection():
            raise Exception("ComfyUI server is not accessible")
        
        # Load workflow template
        template_path = comfyui_config.get("workflow_template", "templates/manga_workflow.json")
        workflow_template = client.load_workflow_template(template_path)
        
        # Prepare output directory
        storage_config = config.get_storage_config()
        project_dir = Path(storage_config.get("base_path", "user_projects")) / project_id
        output_dir = project_dir / "outputs"
        ensure_directory_exists(output_dir)
        
        # Process each storyboard item
        job = production_jobs.get(project_id)
        if not job:
            return
        
        job.status = "running"
        
        for i, item in enumerate(storyboard.items):
            await websocket_manager.send_progress(
                project_id,
                "production",
                i + 1,
                len(storyboard.items),
                f"Generating page {item.page}/{len(storyboard.items)}"
            )
            
            # Update workflow with item data
            workflow = client.update_workflow_prompt(
                workflow_template,
                prompt=item.prompt,
                negative_prompt="low quality, blurry, distorted",
                seed=item.seed,
                control_image_path=item.control_image_path
            )
            
            # Queue prompt
            prompt_id = client.queue_prompt(workflow)
            
            # Wait for completion (simplified - should use WebSocket listener)
            await asyncio.sleep(5)
            
            # Download generated image (simplified - should get actual filename)
            # In production, use WebSocket to get actual output filename
            try:
                # Placeholder: Save a dummy file
                # In production, download actual generated image
                output_path = output_dir / f"page_{item.page:03d}.png"
                output_path.touch()  # Placeholder
                
                # Update storyboard item
                item.generated_image_path = str(output_path)
            except Exception as e:
                logger.warning(f"Error saving image for page {item.page}: {e}")
            
            job.completed_frames = i + 1
            job.progress = int((i + 1) / len(storyboard.items) * 100)
        
        job.status = "completed"
        await websocket_manager.send_log(project_id, "info", "Batch production completed")
        
        # Update project status
        project.status = "completed"
    
    except Exception as e:
        logger.error(f"Error in production task: {e}")
        if project_id in production_jobs:
            production_jobs[project_id].status = "failed"
        await websocket_manager.send_log(project_id, "error", f"Production failed: {str(e)}")


@router.get("/production-status/{project_id}")
async def get_production_status(project_id: str) -> ProductionJob:
    """
    Get production job status.
    
    Args:
        project_id: Project identifier
        
    Returns:
        Production job object
        
    Raises:
        HTTPException: If job not found
    """
    if project_id not in production_jobs:
        raise HTTPException(status_code=404, detail="Production job not found")
    
    return production_jobs[project_id]


@router.post("/refine-frame/{project_id}/{page}")
async def refine_frame(
    project_id: str,
    page: int,
    prompt: Optional[str] = None,
    seed: Optional[int] = None
) -> dict:
    """
    Regenerate a specific frame with modified parameters.
    
    Args:
        project_id: Project identifier
        page: Page number to regenerate
        prompt: Optional new prompt
        seed: Optional new seed
        
    Returns:
        Refinement result
    """
    try:
        if project_id not in projects_db:
            raise HTTPException(status_code=404, detail="Project not found")
        
        project = projects_db[project_id]
        
        # Load storyboard
        storage_config = config.get_storage_config()
        project_dir = Path(storage_config.get("base_path", "user_projects")) / project_id
        storyboard_file = project_dir / "storyboard" / "storyboard.json"
        
        if not storyboard_file.exists():
            raise HTTPException(status_code=404, detail="Storyboard not found")
        
        with open(storyboard_file, 'r', encoding='utf-8') as f:
            storyboard_data = json.load(f)
        
        from app.models.project import Storyboard
        storyboard = Storyboard(**storyboard_data)
        
        # Find item
        item = next((item for item in storyboard.items if item.page == page), None)
        if not item:
            raise HTTPException(status_code=404, detail=f"Page {page} not found")
        
        # Update parameters
        if prompt:
            item.prompt = prompt
        if seed is not None:
            item.seed = seed
        
        # Generate using ComfyUI
        comfyui_config = config.get_comfyui_config()
        client = ComfyUIClient(api_url=comfyui_config.get("api_url", "http://localhost:8188"))
        
        template_path = comfyui_config.get("workflow_template", "templates/manga_workflow.json")
        workflow_template = client.load_workflow_template(template_path)
        
        workflow = client.update_workflow_prompt(
            workflow_template,
            prompt=item.prompt,
            negative_prompt="low quality, blurry",
            seed=item.seed,
            control_image_path=item.control_image_path
        )
        
        prompt_id = client.queue_prompt(workflow)
        
        # Save updated storyboard
        with open(storyboard_file, 'w', encoding='utf-8') as f:
            json.dump(storyboard.dict(), f, indent=2, ensure_ascii=False)
        
        return {
            "message": "Frame refinement queued",
            "prompt_id": prompt_id,
            "page": page
        }
    
    except Exception as e:
        logger.error(f"Error refining frame: {e}")
        raise HTTPException(status_code=500, detail=str(e))
