"""
Project data models for Manhua Generator.
Defines data structures for projects, storyboards, and workflow states.
"""

from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class ProjectBase(BaseModel):
    """Base project model with common fields."""
    name: str = Field(..., description="Project name")
    description: str = Field(..., description="Project description")
    background: str = Field(..., description="Story background")


class ProjectCreate(ProjectBase):
    """Model for creating a new project."""
    reference_image_path: str = Field(..., description="Path to reference image")


class Project(ProjectBase):
    """Complete project model."""
    id: str = Field(..., description="Unique project ID")
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    status: str = Field(default="setup", description="Current workflow step")
    reference_image_path: str = Field(..., description="Path to reference image")
    story_bible: Optional[str] = Field(None, description="Final story outline")
    trigger_word: Optional[str] = Field(None, description="LoRA trigger word")
    lora_model_path: Optional[str] = Field(None, description="Path to trained LoRA model")
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": "proj_123",
                "name": "Office Romance",
                "description": "A romantic story",
                "background": "Office setting",
                "status": "setup"
            }
        }


class StoryboardItem(BaseModel):
    """Single storyboard frame model."""
    page: int = Field(..., description="Page number")
    shot_type: str = Field(..., description="Shot type (close-up, wide, etc.)")
    prompt: str = Field(..., description="Image generation prompt")
    dialogue: Optional[str] = Field(None, description="Dialogue text")
    control_image_path: Optional[str] = Field(None, description="Path to control image (sketch/pose)")
    seed: Optional[int] = Field(None, description="Random seed for generation")
    generated_image_path: Optional[str] = Field(None, description="Path to generated image")


class Storyboard(BaseModel):
    """Complete storyboard model."""
    project_id: str = Field(..., description="Associated project ID")
    items: List[StoryboardItem] = Field(default_factory=list, description="Storyboard frames")
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)


class LLMOptimizationRequest(BaseModel):
    """Request model for LLM background optimization."""
    background: str = Field(..., description="Short background description")
    model: Optional[str] = Field(None, description="LLM model to use")


class LLMOptimizationResponse(BaseModel):
    """Response model for LLM background optimization."""
    optimized_options: List[str] = Field(..., description="List of optimized background options")
    questions: List[Dict[str, str]] = Field(..., description="Follow-up questions")


class InterviewAnswer(BaseModel):
    """Model for interview question answers."""
    question_id: str = Field(..., description="Question identifier")
    answer: str = Field(..., description="User's answer")


class StoryBibleRequest(BaseModel):
    """Request model for generating final story bible."""
    optimized_background: str = Field(..., description="Selected optimized background")
    answers: List[InterviewAnswer] = Field(..., description="User's interview answers")
    trigger_word: str = Field(..., description="Character trigger word")


class AssetGenerationConfig(BaseModel):
    """Configuration for asset generation."""
    count: int = Field(default=20, ge=1, description="Number of images to generate")
    include_full_body: bool = Field(default=True, description="Include full body shots")
    include_close_up: bool = Field(default=True, description="Include close-up shots")
    include_poses: bool = Field(default=True, description="Include various poses")
    include_outfits: bool = Field(default=True, description="Include different outfits")


class TrainingConfig(BaseModel):
    """Configuration for LoRA training."""
    epochs: int = Field(default=10, ge=1, description="Number of training epochs")
    batch_size: int = Field(default=1, ge=1, description="Batch size")
    learning_rate: float = Field(default=0.0001, gt=0, description="Learning rate")
    base_model_path: str = Field(..., description="Path to base model")


class ProductionJob(BaseModel):
    """Model for production job."""
    project_id: str = Field(..., description="Associated project ID")
    storyboard_id: str = Field(..., description="Storyboard ID")
    status: str = Field(default="pending", description="Job status")
    progress: int = Field(default=0, ge=0, le=100, description="Progress percentage")
    total_frames: int = Field(..., description="Total number of frames")
    completed_frames: int = Field(default=0, description="Completed frames")
    created_at: datetime = Field(default_factory=datetime.now)
