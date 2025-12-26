"""
Step 2 API endpoints: Asset Generation and Tagging.
Handles image generation, WD14 tagging, and asset management.
"""

import logging
import asyncio
from fastapi import APIRouter, HTTPException, BackgroundTasks
from pathlib import Path
from typing import List

from app.models.project import AssetGenerationConfig
from app.core.image_generator import create_image_generator
from app.core.wd14_tagger import WD14Tagger
from app.config import config
from app.api.projects import projects_db
from app.utils.file_utils import copy_file
from app.utils.websocket_manager import websocket_manager

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/generate-character-sheet")
async def generate_character_sheet(
    project_id: str,
    background_tasks: BackgroundTasks
) -> dict:
    """
    Generate character sheet from reference image.
    
    Args:
        project_id: Project identifier
        background_tasks: FastAPI background tasks
        
    Returns:
        Job status
    """
    try:
        # Validate project exists
        if project_id not in projects_db:
            raise HTTPException(status_code=404, detail="Project not found")
        
        project = projects_db[project_id]
        ref_image_path = project.reference_image_path
        
        # Get image generator configuration
        img_gen_config = config.get_image_gen_config()
        provider = img_gen_config.get("provider", "nanobanana")
        
        # Create image generator
        if provider == "nanobanana":
            nanobanana_config = img_gen_config.get("nanobanana", {})
            generator = create_image_generator(
                provider,
                api_url=nanobanana_config.get("api_url", "http://localhost:7860"),
                timeout=nanobanana_config.get("timeout", 300)
            )
        else:
            raise ValueError(f"Unsupported image generator: {provider}")
        
        # Generate character sheet prompts
        character_prompts = [
            f"{project.trigger_word}, character sheet, full body, front view, white background",
            f"{project.trigger_word}, character sheet, full body, side view, white background",
            f"{project.trigger_word}, character sheet, close-up portrait, front view",
            f"{project.trigger_word}, character sheet, various expressions, grid layout"
        ]
        
        # Start background generation
        background_tasks.add_task(
            _generate_character_sheet_task,
            project_id,
            generator,
            ref_image_path,
            character_prompts
        )
        
        return {
            "status": "started",
            "message": "Character sheet generation started"
        }
    
    except Exception as e:
        logger.error(f"Error generating character sheet: {e}")
        raise HTTPException(status_code=500, detail=str(e))


async def _generate_character_sheet_task(
    project_id: str,
    generator,
    ref_image_path: str,
    prompts: List[str]
):
    """Background task for character sheet generation."""
    try:
        project_dir = Path(config.get_storage_config().get("base_path", "user_projects")) / project_id
        output_dir = project_dir / "assets_raw"
        
        for i, prompt in enumerate(prompts):
            await websocket_manager.send_progress(
                project_id,
                "character_sheet",
                i + 1,
                len(prompts),
                f"Generating character sheet image {i+1}/{len(prompts)}"
            )
            
            result = generator.generate(prompt, ref_image_path=ref_image_path)
            copy_file(Path(result["image_path"]), output_dir)
        
        await websocket_manager.send_log(project_id, "info", "Character sheet generation completed")
    
    except Exception as e:
        logger.error(f"Error in character sheet generation task: {e}")
        await websocket_manager.send_log(project_id, "error", f"Generation failed: {str(e)}")


@router.post("/generate-training-assets")
async def generate_training_assets(
    project_id: str,
    config_data: AssetGenerationConfig,
    background_tasks: BackgroundTasks
) -> dict:
    """
    Generate training asset images.
    
    Args:
        project_id: Project identifier
        config_data: Generation configuration
        background_tasks: FastAPI background tasks
        
    Returns:
        Job status
    """
    try:
        # Validate project exists
        if project_id not in projects_db:
            raise HTTPException(status_code=404, detail="Project not found")
        
        project = projects_db[project_id]
        ref_image_path = project.reference_image_path
        trigger_word = project.trigger_word or "character"
        
        # Get image generator
        img_gen_config = config.get_image_gen_config()
        provider = img_gen_config.get("provider", "nanobanana")
        
        if provider == "nanobanana":
            nanobanana_config = img_gen_config.get("nanobanana", {})
            generator = create_image_generator(
                provider,
                api_url=nanobanana_config.get("api_url", "http://localhost:7860"),
                timeout=nanobanana_config.get("timeout", 300)
            )
        else:
            raise ValueError(f"Unsupported image generator: {provider}")
        
        # Generate prompts based on configuration
        prompts = _generate_training_prompts(trigger_word, config_data)
        
        # Start background generation
        background_tasks.add_task(
            _generate_training_assets_task,
            project_id,
            generator,
            ref_image_path,
            prompts,
            trigger_word
        )
        
        return {
            "status": "started",
            "message": f"Training asset generation started ({len(prompts)} images)"
        }
    
    except Exception as e:
        logger.error(f"Error generating training assets: {e}")
        raise HTTPException(status_code=500, detail=str(e))


def _generate_training_prompts(trigger_word: str, config: AssetGenerationConfig) -> List[str]:
    """
    Generate training prompts based on configuration.
    
    Args:
        trigger_word: Character trigger word
        config: Generation configuration
        
    Returns:
        List of prompts
    """
    prompts = []
    
    if config.include_full_body:
        prompts.extend([
            f"{trigger_word}, full body, standing, simple background",
            f"{trigger_word}, full body, sitting, simple background",
            f"{trigger_word}, full body, walking, simple background"
        ])
    
    if config.include_close_up:
        prompts.extend([
            f"{trigger_word}, close-up, portrait, looking at viewer",
            f"{trigger_word}, close-up, portrait, looking away",
            f"{trigger_word}, close-up, portrait, smiling"
        ])
    
    if config.include_poses:
        prompts.extend([
            f"{trigger_word}, dynamic pose, action",
            f"{trigger_word}, casual pose, relaxed",
            f"{trigger_word}, formal pose, elegant"
        ])
    
    if config.include_outfits:
        prompts.extend([
            f"{trigger_word}, different outfit, casual clothes",
            f"{trigger_word}, different outfit, formal clothes",
            f"{trigger_word}, different outfit, sportswear"
        ])
    
    # Fill remaining slots with variations
    while len(prompts) < config.count:
        prompts.append(f"{trigger_word}, random variation, simple background")
    
    return prompts[:config.count]


async def _generate_training_assets_task(
    project_id: str,
    generator,
    ref_image_path: str,
    prompts: List[str],
    trigger_word: str
):
    """Background task for training asset generation."""
    try:
        project_dir = Path(config.get_storage_config().get("base_path", "user_projects")) / project_id
        output_dir = project_dir / "assets_training"
        
        for i, prompt in enumerate(prompts):
            await websocket_manager.send_progress(
                project_id,
                "training_assets",
                i + 1,
                len(prompts),
                f"Generating training image {i+1}/{len(prompts)}"
            )
            
            result = generator.generate(prompt, ref_image_path=ref_image_path)
            image_path = copy_file(Path(result["image_path"]), output_dir)
            
            # Tag image with WD14
            tagger_config = config.get("wd14_tagger", {})
            tagger = WD14Tagger(
                model_path=tagger_config.get("model_path"),
                threshold=tagger_config.get("threshold", 0.35)
            )
            tagger.tag_image(str(image_path), trigger_word=trigger_word)
            
            # Reload assets after tagging
            await websocket_manager.send_log(project_id, "info", f"Tagged image: {image_path.name}")
        
        await websocket_manager.send_log(project_id, "info", "Training asset generation completed")
        
        # Update project status
        if project_id in projects_db:
            projects_db[project_id].status = "training"
    
    except Exception as e:
        logger.error(f"Error in training asset generation task: {e}")
        await websocket_manager.send_log(project_id, "error", f"Generation failed: {str(e)}")


@router.get("/assets/{project_id}")
async def list_assets(project_id: str) -> dict:
    """
    List all assets for a project.
    
    Args:
        project_id: Project identifier
        
    Returns:
        List of assets with paths and tags
    """
    try:
        if project_id not in projects_db:
            raise HTTPException(status_code=404, detail="Project not found")
        
        project_dir = Path(config.get_storage_config().get("base_path", "user_projects")) / project_id
        training_dir = project_dir / "assets_training"
        
        assets = []
        if training_dir.exists():
            for image_file in training_dir.glob("*.png"):
                txt_file = image_file.with_suffix('.txt')
                tags = ""
                if txt_file.exists():
                    with open(txt_file, 'r', encoding='utf-8') as f:
                        tags = f.read().strip()
                
                assets.append({
                    "image_path": str(image_file),
                    "tags": tags,
                    "filename": image_file.name
                })
        
        return {"assets": assets}
    
    except Exception as e:
        logger.error(f"Error listing assets: {e}")
        raise HTTPException(status_code=500, detail=str(e))
