"""
Unit tests for file utility functions.
"""

import pytest
import tempfile
from pathlib import Path
from app.utils.file_utils import (
    create_project_directory,
    generate_project_id,
    get_file_size,
    ensure_directory_exists
)


def test_generate_project_id():
    """Test project ID generation."""
    project_id = generate_project_id()
    assert project_id.startswith('proj_')
    assert len(project_id) > 10


def test_create_project_directory():
    """Test project directory creation."""
    with tempfile.TemporaryDirectory() as tmpdir:
        project_id = generate_project_id()
        project_dir = create_project_directory(project_id, tmpdir)
        
        assert project_dir.exists()
        assert (project_dir / "assets_raw").exists()
        assert (project_dir / "assets_training").exists()
        assert (project_dir / "models").exists()
        assert (project_dir / "storyboard").exists()
        assert (project_dir / "outputs").exists()


def test_get_file_size():
    """Test getting file size."""
    with tempfile.NamedTemporaryFile(delete=False) as tmpfile:
        tmpfile.write(b"test content")
        tmpfile_path = Path(tmpfile.name)
    
    try:
        size = get_file_size(tmpfile_path)
        assert size > 0
    finally:
        tmpfile_path.unlink()


def test_ensure_directory_exists():
    """Test ensuring directory exists."""
    with tempfile.TemporaryDirectory() as tmpdir:
        new_dir = Path(tmpdir) / "new" / "nested" / "directory"
        ensure_directory_exists(new_dir)
        assert new_dir.exists()
        assert new_dir.is_dir()
