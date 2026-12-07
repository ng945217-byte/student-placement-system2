"""
predictions.py — Placement Prediction API router for Phase 4.

Endpoints:
  POST /api/v1/predictions/         — Submit features, get prediction + SHAP
  GET  /api/v1/predictions/         — List own prediction history
  GET  /api/v1/predictions/history  — Dedicated history listing endpoint
  GET  /api/v1/predictions/{id}     — Get full prediction result with SHAP
"""

from typing import List
from fastapi import APIRouter, Depends, Request, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.prediction import (
    PredictionRequest,
    PredictionResponse,
    PredictionHistoryItem,
)
from app.core.dependencies import get_current_user, require_student, get_client_ip
from app.models.user import User
from app.services import prediction_service

router = APIRouter()


@router.post(
    "",
    response_model=PredictionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Submit student features and get placement prediction",
)
@router.post(
    "/",
    response_model=PredictionResponse,
    status_code=status.HTTP_201_CREATED,
    include_in_schema=False,
)
def create_prediction(
    data: PredictionRequest,
    current_user: User = Depends(require_student),
    db: Session = Depends(get_db),
):
    """
    Submits academic and employability feature vectors:
      - Validates input features against bounds and supported categories.
      - Derives student identity securely from the authenticated bearer token.
      - Executes model inference using the active production pipeline.
      - Computes individual SHAP factor contributions.
      - Provides human-readable labels and actionable recommendations.
      - Persists the prediction snapshot to the database.
    """
    try:
        return prediction_service.create_student_prediction(
            db=db,
            current_user=current_user,
            data=data,
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(e),
        )


@router.get(
    "/history",
    response_model=List[PredictionHistoryItem],
    summary="List prediction history for current student (dedicated route)",
)
def get_prediction_history(
    current_user: User = Depends(require_student),
    db: Session = Depends(get_db),
):
    """
    Returns all predictions made by the authenticated student,
    ordered newest first.
    """
    return prediction_service.get_user_prediction_history(db=db, user_id=current_user.id)


@router.get(
    "",
    response_model=List[PredictionHistoryItem],
    summary="List prediction history for current student",
)
@router.get(
    "/",
    response_model=List[PredictionHistoryItem],
    include_in_schema=False,
)
def list_predictions(
    current_user: User = Depends(require_student),
    db: Session = Depends(get_db),
):
    """Returns all predictions made by the logged-in student."""
    return prediction_service.get_user_prediction_history(db=db, user_id=current_user.id)


@router.get(
    "/{prediction_id}",
    response_model=PredictionResponse,
    summary="Get full details of one prediction with SHAP explanations",
)
def get_prediction(
    prediction_id: int,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Returns the complete prediction outcome including individual SHAP contributions
    and personalized recommendations.
    
    Authorization:
      - Students can only view their own predictions.
      - Admins can view any student prediction; every administrative inspection is audited.
    """
    ip_address = get_client_ip(request)
    return prediction_service.get_prediction_detail(
        db=db,
        prediction_id=prediction_id,
        current_user=current_user,
        ip_address=ip_address,
    )
