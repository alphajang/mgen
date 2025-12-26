from fastapi import APIRouter, HTTPException
from app.schemas.project import Project, ProjectCreate
from app.services.project_manager import project_manager

router = APIRouter()

@router.post("/", response_model=Project)
async def create_project(project: ProjectCreate):
    return project_manager.create_project(project)

@router.get("/")
async def list_projects():
    return project_manager.list_projects()
