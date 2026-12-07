"""
predict.py
==========
Inference + SHAP Explanation Service.

Delegates core execution to prediction_service while maintaining full backward
compatibility with existing callers, scripts, and legacy tests.
"""

from typing import Dict, Any, Optional
from pathlib import Path

from app.services.model_loader import load_production_model
from app.services.prediction_service import (
    compute_prediction_and_explanation,
    FEATURE_LABELS,
    ADVICE_MAP,
)

# ---------------------------------------------------------------------------
# Backward Compatibility Wrappers
# ---------------------------------------------------------------------------

def load_production_pipeline() -> dict:
    """Loads and returns the production pipeline bundle dict."""
    return load_production_model()


def clear_pipeline_cache():
    """Invalidates the in-memory model cache."""
    from app.services import model_loader
    model_loader._cached_pipeline_data = None
    model_loader._cached_pipeline_version = None


def run_prediction(input_data: dict) -> dict:
    """
    Run prediction + SHAP explanation pipeline for one student.

    Args:
        input_data: dict with the required Kaggle feature keys:
          gender, ssc_p, ssc_b, hsc_p, hsc_b, hsc_s,
          degree_p, degree_t, workex, etest_p, specialisation, mba_p

    Returns:
        dict with:
          predicted_outcome      : 'Placed' or 'Not Placed'
          placement_probability  : float 0.0 to 1.0
          decision_threshold     : float (e.g. 0.60)
          model_version          : str
          explanation_status     : 'available' or 'unavailable'
          shap_contributions     : list of {feature, label, value, contribution}
          recommendations        : list of {area, title, message, suggestion, priority}
    """
    return compute_prediction_and_explanation(input_data)
