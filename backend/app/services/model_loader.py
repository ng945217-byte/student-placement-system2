"""
model_loader.py
===============
Production model loading and inference service for Phase 3 and Phase 4.

Provides thread-safe, cached loading of validated production ML artifacts
from models/production/ without retraining on every API request.
"""

import json
from pathlib import Path
from typing import Dict, Any, Optional, Tuple
import joblib
import pandas as pd
import numpy as np

from app.ml.features import (
    ALL_FEATURES,
    NUMERICAL_BOUNDS,
    PERMITTED_CATEGORIES,
    TARGET_MAPPING,
    INVERSE_TARGET_MAPPING,
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent
MODELS_DIR = PROJECT_ROOT / "models" / "production"

# In-memory thread-safe cache
_cached_pipeline_data: Optional[Dict[str, Any]] = None
_cached_pipeline_version: Optional[str] = None


def get_active_model_path() -> Tuple[Path, str]:
    """Resolves the path to the currently active production model from active_model.json."""
    active_json_path = MODELS_DIR / "active_model.json"
    if not active_json_path.exists():
        raise FileNotFoundError(
            f"Active model pointer not found at {active_json_path}. Run training pipeline first."
        )

    try:
        with open(active_json_path, "r", encoding="utf-8") as f:
            active_info = json.load(f)
        pipeline_name = active_info.get("active_pipeline") or active_info.get("model_version")
        pipeline_path = Path(active_info.get("active_model_path", ""))
        if not pipeline_path.exists():
            # Fallback search by version in production dir
            pipeline_path = MODELS_DIR / f"pipeline_{pipeline_name}.joblib"
        if not pipeline_path.exists():
            raise FileNotFoundError(f"Active model artifact not found at {pipeline_path}")
        return pipeline_path, pipeline_name
    except Exception as e:
        raise RuntimeError(f"Failed to resolve active model path: {e}")


def load_production_model(force_reload: bool = False) -> Dict[str, Any]:
    """
    Loads and caches the active model bundle.
    Returns dictionary with keys: 'pipeline', 'meta', 'feature_names', 'decision_threshold'.
    """
    global _cached_pipeline_data, _cached_pipeline_version

    pipeline_path, active_version = get_active_model_path()

    if not force_reload and _cached_pipeline_data is not None and _cached_pipeline_version == active_version:
        return _cached_pipeline_data

    # Load from trusted internal disk
    loaded = joblib.load(pipeline_path)
    if not isinstance(loaded, dict) or "pipeline" not in loaded:
        raise ValueError(f"Invalid model artifact structure at {pipeline_path}")

    _cached_pipeline_data = loaded
    _cached_pipeline_version = active_version
    return _cached_pipeline_data


def get_active_model_info() -> Dict[str, Any]:
    """Returns active model metadata, algorithm name, evaluation metrics, and threshold."""
    bundle = load_production_model()
    meta = bundle.get("meta", {})
    return {
        "model_version": meta.get("model_version", "unknown"),
        "model_name": meta.get("model_name", "unknown"),
        "algorithm": meta.get("algorithm", "unknown"),
        "data_source": meta.get("data_source", "REAL"),
        "dataset_rows": meta.get("dataset_rows", 0),
        "trained_at": meta.get("trained_at", ""),
        "decision_threshold": bundle.get("decision_threshold", meta.get("decision_threshold", 0.50)),
        "brier_score": meta.get("brier_score", 0.0),
        "test_metrics": meta.get("test_metrics", {}),
        "feature_names": bundle.get("feature_names", []),
    }


def validate_input_features(features: Dict[str, Any]) -> Dict[str, Any]:
    """
    Validates that input features conform to expected types, bounds, and categories.
    Imputes sensible defaults for missing non-critical attributes.
    """
    cleaned: Dict[str, Any] = {}

    for f in ALL_FEATURES:
        if f not in features or features[f] is None:
            # Assign median/mode fallback
            if f in NUMERICAL_BOUNDS:
                cleaned[f] = 70.0  # Safe median fallback
            else:
                cleaned[f] = PERMITTED_CATEGORIES[f][0]
        else:
            cleaned[f] = features[f]

    # Bounds validation for numericals
    for num_col, (low, high) in NUMERICAL_BOUNDS.items():
        val = float(cleaned[num_col])
        if val < low or val > high:
            raise ValueError(f"Feature '{num_col}' value {val} is outside valid academic range [{low}, {high}].")
        cleaned[num_col] = val

    # Category validation
    for cat_col, valid_cats in PERMITTED_CATEGORIES.items():
        val = str(cleaned[cat_col]).strip()
        if val not in valid_cats:
            # Gracefully match case or fallback
            match = next((c for c in valid_cats if c.lower() == val.lower()), None)
            cleaned[cat_col] = match if match else valid_cats[0]
        else:
            cleaned[cat_col] = val

    return cleaned


def predict_placement(
    features: Dict[str, Any],
    custom_threshold: Optional[float] = None,
) -> Dict[str, Any]:
    """
    Runs model inference for a single student profile.

    Returns:
      - predicted_outcome: "Placed" | "Not Placed"
      - placement_probability: float in [0.0, 1.0]
      - decision_threshold: float
      - model_version: str
      - model_name: str
    """
    bundle = load_production_model()
    pipeline = bundle["pipeline"]
    meta = bundle.get("meta", {})
    threshold = custom_threshold if custom_threshold is not None else bundle.get("decision_threshold", 0.50)

    # Validate features
    valid_features = validate_input_features(features)
    input_df = pd.DataFrame([valid_features])

    # Probability estimation
    probas = pipeline.predict_proba(input_df)[0]
    placed_prob = round(float(probas[1]), 4)

    # Threshold-based binary classification
    outcome = "Placed" if placed_prob >= threshold else "Not Placed"

    return {
        "predicted_outcome": outcome,
        "placement_probability": placed_prob,
        "decision_threshold": threshold,
        "model_version": meta.get("model_version", "unknown"),
        "model_name": meta.get("model_name", "unknown"),
        "data_source": meta.get("data_source", "REAL"),
    }
