from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, HttpUrl
from uuid import uuid4

router = APIRouter(prefix="/api/projects", tags=["Projects"])

projects = []

class ProjectCreate(BaseModel):
    repository_url: HttpUrl
    requirement: str

@router.post("/")
def create_project(data: ProjectCreate):
    if not data.requirement.strip():
        raise HTTPException(
            status_code=400,
            detail="Engineering requirement cannot be empty"
        )

    project = {
        "id": str(uuid4()),
        "repository_url": str(data.repository_url),
        "requirement": data.requirement,
        "status": "registered"
    }

    projects.append(project)

    return {
        "message": "Research project registered successfully",
        "project": project
    }

@router.get("/")
def get_projects():
    return {
        "total": len(projects),
        "projects": projects
    }