"""
main.py — FastAPI application entry point.

This file:
  1. Creates the FastAPI app instance.
  2. Configures CORS (Cross-Origin Resource Sharing) so the React frontend
     can call the backend API from a different port (5173 → 8000).
  3. Registers all API routers under the /api/v1 prefix.
  4. Provides a /health endpoint for verifying the server is running.
"""

import logging
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from app.config import get_settings
from app.routers import auth, students, predictions, recommendations, admin

logger = logging.getLogger("placement_system")
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")

settings = get_settings()

app = FastAPI(
    title="Student Placement Prediction API",
    description=(
        "AI/ML-based system for predicting student placement probability. "
        "Provides prediction, SHAP explanations, skill-gap analysis, and recommendations."
    ),
    version="1.0.0",
    docs_url="/api/docs",       # Swagger UI at http://localhost:8000/api/docs
    redoc_url="/api/redoc",     # ReDoc UI at http://localhost:8000/api/redoc
)

# ---------------------------------------------------------------------------
# CORS Middleware
# ---------------------------------------------------------------------------
# Without this, browsers will block requests from http://localhost:5173
# (React frontend) to http://localhost:8000 (FastAPI backend).
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# API Routers
# ---------------------------------------------------------------------------
# Each router handles a specific domain of the application.
# All routes are versioned under /api/v1 so future versions won't break clients.
app.include_router(auth.router,            prefix="/api/v1/auth",          tags=["Authentication"])
app.include_router(students.router,        prefix="/api/v1/students",      tags=["Students"])
app.include_router(predictions.router,     prefix="/api/v1/predictions",   tags=["Predictions"])
app.include_router(recommendations.router, prefix="/api/v1/recommendations", tags=["Recommendations"])
app.include_router(admin.router,           prefix="/api/v1/admin",         tags=["Admin"])

# ---------------------------------------------------------------------------
# Global Exception Handler (Prevents stack trace / sensitive leak in production)
# ---------------------------------------------------------------------------
@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled error on {request.method} {request.url.path}: {exc}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "An internal server error occurred. Please contact the administrator."},
    )


# ---------------------------------------------------------------------------
# Health Check Endpoints
# ---------------------------------------------------------------------------
@app.get("/health", tags=["Health"])
@app.get("/api/v1/health", tags=["Health"])
def health_check():
    """
    Returns a simple status response.
    Used to verify that the API server is running correctly.
    Test it at: http://localhost:8000/health
    """
    return {
        "status": "ok",
        "service": "Student Placement Prediction API",
        "version": "1.0.0",
        "environment": settings.APP_ENV,
    }


@app.get("/", tags=["Root"])
def root():
    return {
        "message": "Student Placement Prediction API is running.",
        "docs": "http://localhost:8000/api/docs",
        "health": "http://localhost:8000/health",
    }
