"""
File utility functions for project management and file operations.
"""

import os
import shutil
import uuid
from pathlib import Path
from typing import Optional
import logging

logger = logging.getLogger(__name__)


def create_project_directory(project_id: str, base_path: str = "user_projects") -> Path:
    """
    Create project directory structure.
    
    Args:
        project_id: Unique project identifier
        base_path: Base path for user projects
        
    Returns:
        Path to project root directory
    """
    project_root = Path(base_path) / project_id
    
    # Create subdirectories
    directories = [
        "assets_raw",
        "assets_training",
        "models",
        "storyboard",
        "outputs"
    ]
    
    for directory in directories:
        (project_root / directory).mkdir(parents=True, exist_ok=True)
    
    logger.info(f"Created project directory: {project_root}")
    return project_root


def generate_project_id() -> str:
    """
    Generate unique project ID.
    
    Returns:
        Unique project identifier string
    """
    return f"proj_{uuid.uuid4().hex[:8]}"


def save_uploaded_file(file_content: bytes, destination: Path, filename: Optional[str] = None) -> Path:
    """
    Save uploaded file to destination.
    
    Args:
        file_content: File content bytes
        destination: Destination directory path
        filename: Optional filename (generated if not provided)
        
    Returns:
        Path to saved file
    """
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=True)
    
    if filename is None:
        filename = f"upload_{uuid.uuid4().hex[:8]}.tmp"
    
    file_path = destination / filename
    
    with open(file_path, 'wb') as f:
        f.write(file_content)
    
    logger.info(f"Saved uploaded file: {file_path}")
    return file_path


def copy_file(source: Path, destination: Path) -> Path:
    """
    Copy file from source to destination.
    
    Args:
        source: Source file path
        destination: Destination path (file or directory)
        
    Returns:
        Path to copied file
    """
    source = Path(source)
    destination = Path(destination)
    
    if destination.is_dir():
        destination = destination / source.name
    
    shutil.copy2(source, destination)
    logger.info(f"Copied file: {source} -> {destination}")
    return destination


def move_file(source: Path, destination: Path) -> Path:
    """
    Move file from source to destination.
    
    Args:
        source: Source file path
        destination: Destination path (file or directory)
        
    Returns:
        Path to moved file
    """
    source = Path(source)
    destination = Path(destination)
    
    if destination.is_dir():
        destination = destination / source.name
    
    shutil.move(str(source), str(destination))
    logger.info(f"Moved file: {source} -> {destination}")
    return destination


def get_file_size(file_path: Path) -> int:
    """
    Get file size in bytes.
    
    Args:
        file_path: Path to file
        
    Returns:
        File size in bytes
    """
    return Path(file_path).stat().st_size


def get_directory_size(directory: Path) -> int:
    """
    Get total size of directory in bytes.
    
    Args:
        directory: Path to directory
        
    Returns:
        Total size in bytes
    """
    total_size = 0
    for dirpath, dirnames, filenames in os.walk(directory):
        for filename in filenames:
            filepath = os.path.join(dirpath, filename)
            total_size += os.path.getsize(filepath)
    return total_size


def ensure_directory_exists(path: Path) -> None:
    """
    Ensure directory exists, create if it doesn't.
    
    Args:
        path: Directory path
    """
    Path(path).mkdir(parents=True, exist_ok=True)


def cleanup_temp_files(directory: Path, pattern: str = "*.tmp") -> int:
    """
    Clean up temporary files in directory.
    
    Args:
        directory: Directory to clean
        pattern: File pattern to match
        
    Returns:
        Number of files deleted
    """
    deleted_count = 0
    for file_path in Path(directory).glob(pattern):
        try:
            file_path.unlink()
            deleted_count += 1
        except Exception as e:
            logger.warning(f"Failed to delete {file_path}: {e}")
    
    logger.info(f"Cleaned up {deleted_count} temporary files in {directory}")
    return deleted_count
