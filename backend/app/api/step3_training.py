"""
Step 3 API endpoints: LoRA Training.
Handles Kohya_ss integration for model training.
"""

import logging
import subprocess
import shutil
from pathlib import Path
from fastapi import APIRouter, HTTPException, BackgroundTasks

from app.models.project import TrainingConfig
from app.config import config
from app.api.projects import projects_db
from app.utils.websocket_manager import websocket_manager

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/start-training")
async def start_training(
    project_id: str,
    training_config: TrainingConfig,
    background_tasks: BackgroundTasks
) -> dict:
    """
    Start LoRA training using Kohya_ss.
    
    Args:
        project_id: Project identifier
        training_config: Training configuration
        background_tasks: FastAPI background tasks
        
    Returns:
        Training job status
    """
    try:
        # Validate project exists
        if project_id not in projects_db:
            raise HTTPException(status_code=404, detail="Project not found")
        
        project = projects_db[project_id]
        
        # Get training directory
        storage_config = config.get_storage_config()
        project_dir = Path(storage_config.get("base_path", "user_projects")) / project_id
        training_dir = project_dir / "assets_training"
        
        if not training_dir.exists() or not any(training_dir.glob("*.png")):
            raise HTTPException(status_code=400, detail="No training assets found")
        
        # Start background training task
        background_tasks.add_task(
            _train_lora_task,
            project_id,
            training_config,
            str(training_dir),
            str(project_dir / "models")
        )
        
        return {
            "status": "started",
            "message": "LoRA training started"
        }
    
    except Exception as e:
        logger.error(f"Error starting training: {e}")
        raise HTTPException(status_code=500, detail=str(e))


async def _train_lora_task(
    project_id: str,
    training_config: TrainingConfig,
    training_dir: str,
    output_dir: str
):
    """
    Background task for LoRA training.
    Executes Kohya_ss training script and monitors progress.
    
    Args:
        project_id: Project identifier
        training_config: Training configuration
        training_dir: Directory containing training images
        output_dir: Directory for output model
    """
    try:
        await websocket_manager.send_log(project_id, "info", "Starting LoRA training...")
        
        # Get Kohya_ss configuration
        kohya_config = config.get("kohya_ss", {})
        script_path = kohya_config.get("script_path", "")
        
        if not script_path:
            raise ValueError("Kohya_ss script path not configured")
        
        # Prepare training command
        # Note: Actual command structure depends on Kohya_ss version
        cmd = [
            "py",  # Use py command as per user rules
            script_path,
            "--train_data_dir", training_dir,
            "--output_dir", output_dir,
            "--epochs", str(training_config.epochs),
            "--batch_size", str(training_config.batch_size),
            "--learning_rate", str(training_config.learning_rate),
            "--pretrained_model_name_or_path", training_config.base_model_path
        ]
        
        await websocket_manager.send_log(project_id, "info", f"Running command: {' '.join(cmd)}")
        
        # Execute training with real-time log streaming
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
            universal_newlines=True
        )
        
        # Stream logs via WebSocket
        for line in process.stdout:
            await websocket_manager.send_log(project_id, "info", line.strip())
            
            # Extract progress if available
            if "epoch" in line.lower() or "loss" in line.lower():
                # Try to parse progress (implementation depends on Kohya_ss output format)
                pass
        
        process.wait()
        
        if process.returncode == 0:
            await websocket_manager.send_log(project_id, "info", "Training completed successfully")
            
            # Find generated model file
            model_files = list(Path(output_dir).glob("*.safetensors"))
            if model_files:
                model_path = model_files[0]
                
                # Move to ComfyUI LoRA directory
                comfyui_config = config.get_comfyui_config()
                lora_dir_template = comfyui_config.get("lora_dir", "")
                lora_dir = lora_dir_template.format(project_id=project_id) if lora_dir_template else ""
                
                if lora_dir:
                    lora_path = Path(lora_dir)
                    lora_path.mkdir(parents=True, exist_ok=True)
                    shutil.move(str(model_path), str(lora_path / model_path.name))
                    
                    # Update project
                    if project_id in projects_db:
                        projects_db[project_id].lora_model_path = str(lora_path / model_path.name)
                        projects_db[project_id].status = "storyboard"
                    
                    await websocket_manager.send_log(
                        project_id,
                        "info",
                        f"Model deployed to ComfyUI: {lora_path / model_path.name}"
                    )
        else:
            await websocket_manager.send_log(project_id, "error", f"Training failed with code {process.returncode}")
    
    except Exception as e:
        logger.error(f"Error in training task: {e}")
        await websocket_manager.send_log(project_id, "error", f"Training error: {str(e)}")


@router.get("/training-status/{project_id}")
async def get_training_status(project_id: str) -> dict:
    """
    Get current training status.
    
    Args:
        project_id: Project identifier
        
    Returns:
        Training status information
    """
    try:
        if project_id not in projects_db:
            raise HTTPException(status_code=404, detail="Project not found")
        
        project = projects_db[project_id]
        
        return {
            "status": project.status,
            "lora_model_path": project.lora_model_path,
            "has_model": project.lora_model_path is not None
        }
    
    except Exception as e:
        logger.error(f"Error getting training status: {e}")
        raise HTTPException(status_code=500, detail=str(e))
