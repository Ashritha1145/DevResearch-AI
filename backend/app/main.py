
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


# DEVRESEARCH_CLOUD_SECURITY
import os
import base64
import secrets
from fastapi import Request
from fastapi.responses import JSONResponse

CLOUD_MODE = os.getenv("DEVRESEARCH_CLOUD") == "1"
CLOUD_PASSWORD = os.getenv("DEVRESEARCH_PASSWORD", "")
CLOUD_ORIGIN = os.getenv("DEVRESEARCH_PUBLIC_ORIGIN", "").rstrip("/")

if CLOUD_MODE:
    if len(CLOUD_PASSWORD) < 24:
        raise RuntimeError("A strong cloud password is required")
    if not CLOUD_ORIGIN.startswith("https://"):
        raise RuntimeError("An HTTPS public origin is required")


@app.middleware("http")
async def cloud_security(request: Request, call_next):
    if not CLOUD_MODE:
        return await call_next(request)

    origin = request.headers.get("origin")
    if origin and origin != CLOUD_ORIGIN:
        return JSONResponse(
            {"detail": "Origin not allowed"},
            status_code=403
        )

    expected = base64.b64encode(
        ("admin:" + CLOUD_PASSWORD).encode()
    )

    scheme, _, supplied = request.headers.get(
        "authorization", ""
    ).partition(" ")

    if (
        scheme.lower() != "basic"
        or not secrets.compare_digest(
            supplied.encode(), expected
        )
    ):
        return JSONResponse(
            {"detail": "Authentication required"},
            status_code=401,
            headers={
                "WWW-Authenticate": 'Basic realm="DevResearch AI"',
                "Cache-Control": "no-store"
            }
        )

    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Cache-Control"] = "no-store"

    return response
