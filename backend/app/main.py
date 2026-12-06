
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.projects import router as projects_router
from app.api.repository import router as repository_router


# Initialize FastAPI application
app = FastAPI(
    title="DevResearch AI",
    description="Autonomous Enterprise Software Engineering & Verification Platform",
    version="1.0.0"
)


# Configure CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Register API routers
app.include_router(projects_router)
app.include_router(repository_router)


# Root endpoint
@app.get("/")
def home():
    return {
        "project": "DevResearch AI",
        "message": "Welcome to DevResearch AI",
        "status": "running"
    }


# Health check endpoint
@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "service": "DevResearch AI Backend"
    }


# Application information endpoint
@app.get("/api/info")
def application_info():
    return {
        "name": "DevResearch AI",
        "version": "1.0.0",
        "description": "Autonomous Enterprise Software Engineering & Verification Platform",
        "available_modules": [
            "Project Management",
            "GitHub Repository Analysis",
            "Repository Structure Analysis"
        ]
    }
