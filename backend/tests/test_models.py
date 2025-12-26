"""
Unit tests for data models.
"""

import pytest
from datetime import datetime
from app.models.project import (
    Project,
    ProjectCreate,
    StoryboardItem,
    Storyboard,
    AssetGenerationConfig,
    TrainingConfig
)


def test_project_create():
    """Test ProjectCreate model."""
    project = ProjectCreate(
        name="Test Project",
        description="Test Description",
        background="Test Background",
        reference_image_path="/path/to/image.png"
    )
    
    assert project.name == "Test Project"
    assert project.description == "Test Description"


def test_project():
    """Test Project model."""
    project = Project(
        id="test_123",
        name="Test Project",
        description="Test Description",
        background="Test Background",
        reference_image_path="/path/to/image.png"
    )
    
    assert project.id == "test_123"
    assert project.status == "setup"


def test_storyboard_item():
    """Test StoryboardItem model."""
    item = StoryboardItem(
        page=1,
        shot_type="wide",
        prompt="test prompt",
        dialogue="test dialogue"
    )
    
    assert item.page == 1
    assert item.shot_type == "wide"


def test_storyboard():
    """Test Storyboard model."""
    items = [
        StoryboardItem(page=1, shot_type="wide", prompt="prompt 1"),
        StoryboardItem(page=2, shot_type="close-up", prompt="prompt 2")
    ]
    
    storyboard = Storyboard(
        project_id="test_123",
        items=items
    )
    
    assert len(storyboard.items) == 2
    assert storyboard.project_id == "test_123"


def test_asset_generation_config():
    """Test AssetGenerationConfig model."""
    config = AssetGenerationConfig(
        count=25,
        include_full_body=True,
        include_close_up=True
    )
    
    assert config.count == 25
    assert config.include_full_body is True


def test_training_config():
    """Test TrainingConfig model."""
    config = TrainingConfig(
        epochs=10,
        batch_size=1,
        learning_rate=0.0001,
        base_model_path="/path/to/model.safetensors"
    )
    
    assert config.epochs == 10
    assert config.batch_size == 1
