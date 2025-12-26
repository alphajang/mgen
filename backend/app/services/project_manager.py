import os
import uuid
from datetime import datetime
from app.core.config import settings
from app.schemas.project import Project, ProjectCreate

class ProjectManager:
    def __init__(self):
        self.root = settings.project_root
        os.makedirs(self.root, exist_ok=True)

    def create_project(self, project_in: ProjectCreate) -> Project:
        project_id = str(uuid.uuid4())[:8]
        project_dir = os.path.join(self.root, project_id)
        
        # Create directory structure
        os.makedirs(os.path.join(project_dir, "assets_raw"), exist_ok=True)
        os.makedirs(os.path.join(project_dir, "assets_training"), exist_ok=True)
        os.makedirs(os.path.join(project_dir, "models"), exist_ok=True)
        os.makedirs(os.path.join(project_dir, "storyboard"), exist_ok=True)
        os.makedirs(os.path.join(project_dir, "outputs"), exist_ok=True)
        
        # Save metadata (mocking a DB here by just using JSON file or just returning object)
        # In real app, save to SQLite. For now, simple object return
        
        return Project(
            id=project_id,
            name=project_in.name,
            description=project_in.description,
            created_at=datetime.now()
        )

    def list_projects(self):
        # Scan directory
        projects = []
        if os.path.exists(self.root):
            for name in os.listdir(self.root):
                if os.path.isdir(os.path.join(self.root, name)):
                    projects.append({"id": name, "name": name}) # Simplified
        return projects

project_manager = ProjectManager()
