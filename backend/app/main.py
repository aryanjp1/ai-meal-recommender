"""
Main FastAPI application.

This is the entry point for the backend API.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .config import settings
from .routers import users, meals, recommendations

# Create FastAPI app
app = FastAPI(
    title="AI Meal Recommender API",
    description="Personalized meal recommendations using AI/ML",
    version="1.0.0",
    docs_url="/docs",  # Swagger UI
    redoc_url="/redoc"  # ReDoc
)

# CORS middleware (allow frontend to access API)
# In production, restrict origins to your frontend domain
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production: ["http://localhost:8501"]
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(users.router)
app.include_router(meals.router)
app.include_router(recommendations.router)


@app.get("/")
def root():
    """
    Root endpoint - health check and API info.
    """
    return {
        "message": "AI Meal Recommender API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
        "endpoints": {
            "users": "/users",
            "meals": "/meals",
            "recommendations": "/recommendations"
        }
    }


@app.get("/health")
def health_check():
    """
    Health check endpoint.

    Used by monitoring systems, load balancers, etc.
    """
    return {
        "status": "healthy",
        "environment": settings.APP_ENV
    }
