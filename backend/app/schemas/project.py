from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class ProjectBase(BaseModel):
    name: str
    description: Optional[str] = None
    settings: Optional[dict] = {}

class ProjectCreate(BaseModel):
    name: str
    description: Optional[str] = None

class Project(ProjectBase):
    id: str
    created_at: datetime
    
    class Config:
        from_attributes = True

class StoryBible(BaseModel):
    title: str
    background: str
    characters: List[str]
    style_tags: List[str]
