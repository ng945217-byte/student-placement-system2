"""
recommendations.py - Router for personalized developmental recommendations.
"""
from fastapi import APIRouter

router = APIRouter()

@router.get("/")
def get_recommendations():
    return {"message": "Use /api/v1/predictions for model-driven developmental recommendations."}
