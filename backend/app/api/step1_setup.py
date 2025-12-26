"""
Step 1 API endpoints: Project Setup and Story Optimization.
Handles LLM-based story optimization and interview questions.
"""

import logging
from fastapi import APIRouter, HTTPException
from typing import List

from app.models.project import (
    LLMOptimizationRequest,
    LLMOptimizationResponse,
    InterviewAnswer,
    StoryBibleRequest
)
from app.core.llm_client import create_llm_client, StoryOptimizer
from app.config import config
from app.api.projects import projects_db

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/optimize-background", response_model=LLMOptimizationResponse)
async def optimize_background(request: LLMOptimizationRequest) -> LLMOptimizationResponse:
    """
    Optimize background description using LLM.
    Generates 3 detailed options from short description.
    
    Args:
        request: Optimization request with background text
        
    Returns:
        Response with optimized options and follow-up questions
    """
    try:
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
        
        # Create optimizer and generate options
        optimizer = StoryOptimizer(llm_client)
        optimized_options = optimizer.optimize_background(request.background)
        
        # Generate interview questions (use first option as base)
        questions = optimizer.generate_interview_questions(optimized_options[0])
        
        return LLMOptimizationResponse(
            optimized_options=optimized_options,
            questions=questions
        )
    
    except Exception as e:
        logger.error(f"Error optimizing background: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/generate-story-bible")
async def generate_story_bible(
    project_id: str,
    request: StoryBibleRequest
) -> dict:
    """
    Generate final story bible from optimized background and answers.
    
    Args:
        project_id: Project identifier
        request: Story bible generation request
        
    Returns:
        Generated story bible text
    """
    try:
        # Validate project exists
        if project_id not in projects_db:
            raise HTTPException(status_code=404, detail="Project not found")
        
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
        
        # Create optimizer and generate story bible
        optimizer = StoryOptimizer(llm_client)
        story_bible = optimizer.generate_story_bible(
            optimized_background=request.optimized_background,
            answers=[{"question": a.question_id, "answer": a.answer} for a in request.answers],
            trigger_word=request.trigger_word
        )
        
        # Update project
        project = projects_db[project_id]
        project.story_bible = story_bible
        project.trigger_word = request.trigger_word
        project.status = "assets"
        
        logger.info(f"Generated story bible for project: {project_id}")
        
        return {
            "story_bible": story_bible,
            "trigger_word": request.trigger_word
        }
    
    except Exception as e:
        logger.error(f"Error generating story bible: {e}")
        raise HTTPException(status_code=500, detail=str(e))
