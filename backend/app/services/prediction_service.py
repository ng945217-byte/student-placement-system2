"""
prediction_service.py
=====================
Dedicated prediction and explainability service for Phase 4.

Key Responsibilities:
  1. Load cached versioned ML pipeline & decision threshold from models/production/.
  2. Validate input feature schema and ranges.
  3. Predict placement class and probability.
  4. Compute SHAP explanations with model-appropriate explainers (Tree/Linear/Kernel).
  5. Provide human-readable feature labels and empirical, actionable recommendations.
  6. Enforce role-based access control and admin audit logging.
  7. Handle failures gracefully (e.g. SHAP error returns explanation_status="unavailable"
     without crashing the prediction endpoint).
"""

import json
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime

import numpy as np
import pandas as pd
import shap
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.models.prediction import Prediction
from app.models.model_version import ModelVersion
from app.models.student_profile import StudentProfile
from app.models.audit_log import AuditLog
from app.models.user import User
from app.schemas.prediction import (
    PredictionRequest,
    PredictionResponse,
    PredictionHistoryItem,
    ShapContribution,
    Recommendation,
    AdminPredictionListItem,
    FeaturePerformanceScore,
)
from app.services.model_loader import load_production_model, get_active_model_info
from app.services.scoring_service import compute_feature_scores
from app.ml.features import ALL_FEATURES

logger = logging.getLogger(__name__)

# Human-readable labels for features and one-hot encoded columns
FEATURE_LABELS: Dict[str, str] = {
    "ssc_p": "Secondary School (10th) %",
    "hsc_p": "Higher Secondary (12th) %",
    "degree_p": "Undergraduate Degree % / CGPA",
    "etest_p": "Employability / Aptitude Test Score",
    "mba_p": "Post-Grad / Communication Score",
    "gender_M": "Gender: Male",
    "gender_F": "Gender: Female",
    "gender": "Gender",
    "ssc_b_Central": "10th Board: Central (CBSE/ICSE)",
    "ssc_b_Others": "10th Board: State / Other Board",
    "ssc_b": "10th Board",
    "hsc_b_Central": "12th Board: Central (CBSE/ICSE)",
    "hsc_b_Others": "12th Board: State / Other Board",
    "hsc_b": "12th Board",
    "hsc_s_Commerce": "12th Stream: Commerce",
    "hsc_s_Science": "12th Stream: Science",
    "hsc_s_Arts": "12th Stream: Arts",
    "hsc_s": "12th Stream",
    "degree_t_Comm&Mgmt": "Degree: Commerce & Management",
    "degree_t_Sci&Tech": "Degree: Science & Technology",
    "degree_t_Others": "Degree: Other Field",
    "degree_t": "Degree Field",
    "workex_Yes": "Work Experience / Internships: Completed",
    "workex_No": "Work Experience: None Reported",
    "workex": "Prior Work Experience",
    "specialisation_Mkt&Fin": "Specialisation: Marketing & Finance",
    "specialisation_Mkt&HR": "Specialisation: Marketing & HR",
    "specialisation": "Academic Specialisation",
}

# Empirical recommendations mapping
ADVICE_MAP: Dict[str, Dict[str, str]] = {
    "ssc_p": {
        "title": "Academic Foundation (10th)",
        "message": "Past secondary scores are fixed, but compensating with high aptitude test scores and verified project work helps mitigate corporate screening hurdles.",
    },
    "hsc_p": {
        "title": "Higher Secondary (12th)",
        "message": "Strengthen technical interview readiness, competitive coding, or specialized certifications to offset 12th percentage filters.",
    },
    "degree_p": {
        "title": "Undergraduate Degree CGPA",
        "message": "Degree percentage is one of the strongest placement predictors. Prioritize upcoming semester coursework and target a 3-5% boost.",
    },
    "etest_p": {
        "title": "Employability & Aptitude Test",
        "message": "Practice quantitative aptitude, logical reasoning, and verbal tests on platforms like IndiaBIX or PrepInsta to raise your percentile.",
    },
    "mba_p": {
        "title": "Communication & Core Subject Performance",
        "message": "Focus on business communication, case study presentations, and core electives to improve corporate readiness.",
    },
    "workex": {
        "title": "Industry Experience & Internships",
        "message": "Candidates with practical internships or open-source industry projects have markedly higher placement conversion. Seek relevant internship roles.",
    },
    "specialisation": {
        "title": "Specialisation Alignment",
        "message": "Research corporate recruiter domain preferences for your specialization track and tailor your portfolio accordingly.",
    },
}


def _get_readable_label(feature_name: str) -> str:
    """Returns human-friendly label for a feature or one-hot column."""
    if feature_name in FEATURE_LABELS:
        return FEATURE_LABELS[feature_name]
    for key, label in FEATURE_LABELS.items():
        if feature_name.startswith(key):
            return label
    return feature_name.replace("_", " ").title()


def _get_raw_feature_value(feature_name: str, input_dict: Dict[str, Any]) -> Any:
    """Extracts raw value or indicator for a feature from input."""
    if feature_name in input_dict:
        val = input_dict[feature_name]
        return round(float(val), 2) if isinstance(val, (int, float)) else val

    # Handle one-hot features e.g. workex_Yes -> check input_dict['workex'] == 'Yes'
    for base_col in ["gender", "ssc_b", "hsc_b", "hsc_s", "degree_t", "workex", "specialisation"]:
        prefix = f"{base_col}_"
        if feature_name.startswith(prefix):
            category = feature_name[len(prefix):]
            actual = str(input_dict.get(base_col, ""))
            return 1 if actual.lower() == category.lower() else 0

    return None


def compute_prediction_and_explanation(input_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Executes model inference and SHAP explainability.
    
    Returns dict:
      - predicted_outcome: 'Placed' or 'Not Placed'
      - placement_probability: float
      - decision_threshold: float
      - model_version: str
      - model_name: str
      - explanation_status: 'available' or 'unavailable'
      - shap_contributions: list of dicts
      - recommendations: list of dicts
    """
    try:
        bundle = load_production_model()
    except FileNotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Production ML model artifact not found: {e}. An administrator must trigger training first.",
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to load production model: {str(e)}",
        )

    pipeline = bundle.get("pipeline")
    meta = bundle.get("meta", {})
    feature_names = bundle.get("feature_names", [])
    threshold = float(bundle.get("decision_threshold", meta.get("decision_threshold", 0.50)))
    model_version = meta.get("model_version", "production-active")
    model_name = meta.get("model_name", "Classifier")

    # 1. Prepare input DataFrame
    input_row = {}
    for feat in ALL_FEATURES:
        if feat not in input_data:
            raise ValueError(f"Missing required prediction feature: '{feat}'")
        input_row[feat] = [input_data[feat]]

    input_df = pd.DataFrame(input_row)

    # 2. Probability & Classification
    try:
        probas = pipeline.predict_proba(input_df)[0]
        placed_prob = round(float(probas[1]), 4)
        outcome = "Placed" if placed_prob >= threshold else "Not Placed"
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Model inference failed: {str(e)}",
        )

    # 3. SHAP Explanation
    shap_contributions: List[Dict[str, Any]] = []
    explanation_status = "available"

    try:
        preprocessor = pipeline.named_steps["preprocessor"]
        model = pipeline.named_steps.get("model") or pipeline.named_steps.get("classifier")
        X_trans = preprocessor.transform(input_df)

        model_type = type(model).__name__

        if model_type in (
            "RandomForestClassifier",
            "DecisionTreeClassifier",
            "XGBClassifier",
            "GradientBoostingClassifier",
        ):
            explainer = shap.TreeExplainer(model)
            shap_raw = explainer.shap_values(X_trans)
            if isinstance(shap_raw, list) and len(shap_raw) == 2:
                vals = np.array(shap_raw[1]).flatten()
            elif isinstance(shap_raw, np.ndarray) and shap_raw.ndim == 3:
                vals = shap_raw[0, :, 1]
            elif isinstance(shap_raw, np.ndarray) and shap_raw.ndim == 2:
                vals = shap_raw[0]
            else:
                vals = np.array(shap_raw).flatten()

        elif model_type == "LogisticRegression":
            explainer = shap.LinearExplainer(model, X_trans)
            shap_raw = explainer.shap_values(X_trans)
            vals = shap_raw[0] if shap_raw.ndim > 1 else shap_raw

        else:
            # KernelExplainer for SVM / other models
            background = bundle.get("shap_background", None)
            if background is None or len(background) == 0:
                background = X_trans
            elif len(background) > 15:
                # Fast background sampling to keep request latency < 50ms
                background = shap.sample(background, 15, random_state=42)

            explainer = shap.KernelExplainer(model.predict_proba, background)
            shap_raw = explainer.shap_values(X_trans, nsamples=100, silent=True)

            if isinstance(shap_raw, list):
                raw_mat = np.array(shap_raw[1])
            else:
                raw_mat = np.array(shap_raw)

            if raw_mat.ndim == 3:
                vals = raw_mat[0, :, 1]
            elif raw_mat.ndim == 2:
                vals = raw_mat[0]
            else:
                vals = raw_mat.flatten()

        for i, name in enumerate(feature_names):
            if i < len(vals):
                raw_val = _get_raw_feature_value(name, input_data)
                shap_contributions.append({
                    "feature": name,
                    "label": _get_readable_label(name),
                    "value": raw_val,
                    "contribution": round(float(vals[i]), 4),
                })

        shap_contributions.sort(key=lambda x: abs(x["contribution"]), reverse=True)
        shap_contributions = shap_contributions[:10]

    except Exception as e:
        logger.warning(f"SHAP explanation computation failed: {e}. Gracefully falling back.")
        explanation_status = "unavailable"
        shap_contributions = []

    # 4. Feature Performance Scores (0-100 normalized benchmark)
    feature_scores = compute_feature_scores(input_data)
    feature_score_map = {item["feature"]: item for item in feature_scores if item.get("score") is not None}

    # Enrich shap_contributions with direction, linked performance score, and plain-language explanation
    for sc in shap_contributions:
        contrib = sc["contribution"]
        sc["direction"] = "positive" if contrib >= 0 else "negative"
        base_f = sc["feature"].split("_")[0]
        linked = feature_score_map.get(sc["feature"]) or feature_score_map.get(base_f)
        if linked:
            sc["feature_score"] = linked["score"]
        if contrib > 0:
            sc["explanation"] = f"Pushes prediction towards 'Placed' (+{abs(contrib):.4f}) relative to cohort baseline."
        elif contrib < 0:
            sc["explanation"] = f"Pushes prediction towards 'Not Placed' (-{abs(contrib):.4f}) relative to cohort baseline."
        else:
            sc["explanation"] = "Neutral impact on predicted outcome relative to cohort baseline."

    # 5. Actionable recommendations derived from weak feature scores and negative SHAP factors
    recommendations = _generate_recommendations(
        input_data=input_data,
        shap_contributions=shap_contributions,
        feature_scores=feature_scores,
        predicted_outcome=outcome,
        placed_prob=placed_prob,
    )

    return {
        "predicted_outcome": outcome,
        "placement_probability": placed_prob,
        "decision_threshold": threshold,
        "model_version": model_version,
        "model_name": model_name,
        "explanation_status": explanation_status,
        "shap_contributions": shap_contributions,
        "feature_scores": feature_scores,
        "recommendations": recommendations,
    }


def _generate_recommendations(
    input_data: Dict[str, Any],
    shap_contributions: List[Dict[str, Any]],
    feature_scores: Optional[List[Dict[str, Any]]] = None,
    predicted_outcome: str = "Placed",
    placed_prob: float = 0.5,
) -> List[Dict[str, Any]]:
    """Generates personalized improvement advice derived from weak scores and negative SHAP factors."""
    recommendations: List[Dict[str, Any]] = []
    seen_bases = set()

    # Priority 1: Check weak feature scores (< 75, especially < 50)
    if feature_scores:
        for fs in feature_scores:
            if not fs.get("is_scorable") or fs.get("score") is None:
                continue
            feat = fs["feature"]
            score = fs["score"]
            if score < 75.0 and feat not in seen_bases:
                seen_bases.add(feat)
                prio = "high" if score < 50.0 else "medium"
                if feat in ("mba_p", "communication_score"):
                    recommendations.append({
                        "feature": "mba_p",
                        "title": "Communication Skills Practice",
                        "area": "Communication Skills Practice",
                        "suggestion": "Practice structured case presentations and technical mock interviews to raise communication readiness above the 75-point benchmark.",
                        "message": "Practice structured case presentations and technical mock interviews to raise communication readiness above the 75-point benchmark.",
                        "priority": prio,
                    })
                elif feat == "etest_p":
                    recommendations.append({
                        "feature": "etest_p",
                        "title": "Aptitude Score Enhancement",
                        "area": "Aptitude Score Enhancement",
                        "suggestion": "Practice quantitative problem-solving and logical reasoning assessments to improve online screening percentiles.",
                        "message": "Practice quantitative problem-solving and logical reasoning assessments to improve online screening percentiles.",
                        "priority": prio,
                    })
                elif feat in ("workex", "internships_count"):
                    recommendations.append({
                        "feature": "workex",
                        "title": "Industry Experience & Internships",
                        "area": "Industry Experience & Internships",
                        "suggestion": "Pursue an industry internship or verified open-source engineering project to establish hands-on corporate track record.",
                        "message": "Pursue an industry internship or verified open-source engineering project to establish hands-on corporate track record.",
                        "priority": prio,
                    })
                elif feat == "active_backlogs":
                    recommendations.append({
                        "feature": "active_backlogs",
                        "title": "Academic Backlog Clearance",
                        "area": "Academic Backlog Clearance",
                        "suggestion": "Prioritize clearing active backlogs in upcoming semester examination cycles to satisfy corporate screening filters.",
                        "message": "Prioritize clearing active backlogs in upcoming semester examination cycles to satisfy corporate screening filters.",
                        "priority": "high",
                    })
                elif feat == "degree_p":
                    recommendations.append({
                        "feature": "degree_p",
                        "title": "Undergraduate CGPA Improvement",
                        "area": "Undergraduate CGPA Improvement",
                        "suggestion": "Focus on high-credit semester subjects to raise overall undergraduate aggregate towards the distinction threshold.",
                        "message": "Focus on high-credit semester subjects to raise overall undergraduate aggregate towards the distinction threshold.",
                        "priority": prio,
                    })

    # Priority 2: Negative SHAP contributions
    negative_contributions = [c for c in shap_contributions if c.get("contribution", 0) < -0.01]
    for contrib in negative_contributions:
        feat_name = contrib["feature"]
        base_feat = feat_name.split("_")[0]
        if base_feat in seen_bases:
            continue
        if base_feat in ADVICE_MAP:
            seen_bases.add(base_feat)
            advice = ADVICE_MAP[base_feat]
            prio = "high" if contrib["contribution"] < -0.08 else "medium"
            recommendations.append({
                "feature": base_feat,
                "title": advice["title"],
                "area": advice["title"],
                "suggestion": advice["message"],
                "message": advice["message"],
                "priority": prio,
            })
        if len(recommendations) >= 4:
            break

    # Add general context note (with explicit disclaimer that advice does not guarantee future placement)
    if predicted_outcome == "Not Placed":
        recommendations.append({
            "feature": "overall",
            "title": "Placement Remediation Strategy",
            "area": "Placement Remediation Strategy",
            "suggestion": (
                f"Estimated probability is {placed_prob * 100:.1f}%. "
                "Concentrate on identified weak feature benchmarks and participate in mock recruitment sessions. "
                "Note: Statistical guidance is based on historical cohort patterns and does not guarantee future placement."
            ),
            "message": (
                f"Estimated probability is {placed_prob * 100:.1f}%. "
                "Concentrate on identified weak feature benchmarks and participate in mock recruitment sessions. "
                "Note: Statistical guidance is based on historical cohort patterns and does not guarantee future placement."
            ),
            "priority": "high",
        })
    else:
        recommendations.append({
            "feature": "overall",
            "title": "Competitive Readiness",
            "area": "Competitive Readiness",
            "suggestion": (
                f"Strong placement potential estimated at {placed_prob * 100:.1f}%. "
                "Maintain your academic momentum and rehearse technical and behavioral interview responses. "
                "Note: Statistical guidance is based on historical cohort patterns and does not guarantee future placement."
            ),
            "message": (
                f"Strong placement potential estimated at {placed_prob * 100:.1f}%. "
                "Maintain your academic momentum and rehearse technical and behavioral interview responses. "
                "Note: Statistical guidance is based on historical cohort patterns and does not guarantee future placement."
            ),
            "priority": "low",
        })

    return recommendations


def create_student_prediction(
    db: Session,
    current_user: User,
    data: PredictionRequest,
) -> PredictionResponse:
    """
    Processes a student prediction request:
      - Runs ML pipeline + SHAP.
      - Derives identity from current_user.
      - Persists to database.
      - Returns PredictionResponse.
    """
    input_dict = data.model_dump()

    # Run ML prediction
    result = compute_prediction_and_explanation(input_dict)

    # Determine student_profile_id
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    student_profile_id = profile.id if profile else None

    # Determine active model version DB record
    active_mv = db.query(ModelVersion).filter(ModelVersion.is_active == True).first()
    model_version_id = active_mv.id if active_mv else None

    # Persist record
    record = Prediction(
        user_id=current_user.id,
        student_profile_id=student_profile_id,
        model_version_id=model_version_id,
        input_features=json.dumps(input_dict),
        input_features_json=json.dumps(input_dict),
        predicted_outcome=result["predicted_outcome"],
        placement_probability=result["placement_probability"],
        shap_explanation=json.dumps(result["shap_contributions"]),
        shap_values_json=json.dumps(result["shap_contributions"]),
        recommendations_json=json.dumps(result["recommendations"]),
    )
    db.add(record)

    # Ensure student profile reflects submitted academic features if previously missing
    if profile:
        if profile.ssc_percentage is None and "ssc_p" in input_dict and input_dict["ssc_p"] is not None:
            profile.ssc_percentage = float(input_dict["ssc_p"])
        if profile.hsc_percentage is None and "hsc_p" in input_dict and input_dict["hsc_p"] is not None:
            profile.hsc_percentage = float(input_dict["hsc_p"])
        if profile.degree_percentage is None and "degree_p" in input_dict and input_dict["degree_p"] is not None:
            profile.degree_percentage = float(input_dict["degree_p"])
        if profile.etest_percentage is None and "etest_p" in input_dict and input_dict["etest_p"] is not None:
            profile.etest_percentage = float(input_dict["etest_p"])
        if profile.mba_percentage is None and "mba_p" in input_dict and input_dict["mba_p"] is not None:
            profile.mba_percentage = float(input_dict["mba_p"])
        if "workex" in input_dict and input_dict["workex"]:
            profile.work_experience = (str(input_dict["workex"]).strip().capitalize() == "Yes")
        if profile.gender is None and "gender" in input_dict and input_dict["gender"]:
            profile.gender = "Male" if str(input_dict["gender"]).upper() == "M" else "Female"

    db.commit()
    db.refresh(record)

    return _build_response_object(record, result)


def get_user_prediction_history(
    db: Session,
    user_id: int,
) -> List[PredictionHistoryItem]:
    """Retrieves prediction history for the given user, newest first."""
    records = (
        db.query(Prediction)
        .filter(Prediction.user_id == user_id)
        .order_by(Prediction.created_at.desc())
        .all()
    )

    items = []
    for r in records:
        mv_name = r.model_version.version if r.model_version else "production-active"
        items.append(
            PredictionHistoryItem(
                id=r.id,
                prediction_id=r.id,
                predicted_outcome=r.predicted_outcome,
                predicted_class=r.predicted_outcome,
                placement_probability=r.placement_probability,
                estimated_probability=r.placement_probability,
                decision_threshold=0.60,
                model_version=mv_name,
                created_at=r.created_at,
            )
        )
    return items


def get_prediction_detail(
    db: Session,
    prediction_id: int,
    current_user: User,
    ip_address: Optional[str] = None,
) -> PredictionResponse:
    """
    Retrieves full prediction details.
    Enforces that students can only view their own predictions.
    If an admin accesses a student's prediction, an AuditLog is recorded.
    """
    record = db.query(Prediction).filter(Prediction.id == prediction_id).first()
    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Prediction not found",
        )

    # Authorization check: students can only access their own predictions (404 to avoid enumeration)
    if current_user.role not in ("admin", "tpo") and record.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Prediction not found",
        )

    # If admin/tpo viewing another user's prediction, record audit log
    if current_user.role in ("admin", "tpo") and record.user_id != current_user.id:
        audit = AuditLog(
            user_id=current_user.id,
            action="VIEW_PREDICTION",
            target_type="prediction",
            target_id=str(record.id),
            details=f"Admin inspected prediction record #{record.id} for user #{record.user_id}",
            ip_address=ip_address,
        )
        db.add(audit)
        db.commit()

    # Reconstruct result
    shap_data = json.loads(record.shap_explanation or record.shap_values_json or "[]")
    recs_data = json.loads(record.recommendations_json or "[]")
    mv_name = record.model_version.version if record.model_version else "production-active"
    model_name = record.model_version.model_name if record.model_version else "Classifier"

    result = {
        "predicted_outcome": record.predicted_outcome,
        "placement_probability": record.placement_probability,
        "decision_threshold": 0.60,
        "model_version": mv_name,
        "model_name": model_name,
        "explanation_status": "available" if len(shap_data) > 0 else "unavailable",
        "shap_contributions": shap_data,
        "recommendations": recs_data,
    }

    return _build_response_object(record, result)


def list_admin_predictions(
    db: Session,
    limit: int = 50,
    offset: int = 0,
    search: Optional[str] = None,
) -> List[AdminPredictionListItem]:
    """Lists predictions across all students for the admin dashboard."""
    query = (
        db.query(Prediction, StudentProfile, User)
        .outerjoin(StudentProfile, Prediction.student_profile_id == StudentProfile.id)
        .outerjoin(User, Prediction.user_id == User.id)
        .order_by(Prediction.created_at.desc())
    )

    rows = query.offset(offset).limit(limit).all()
    results = []

    for pred, profile, user in rows:
        name = profile.full_name if profile else (user.full_name if user else "Unknown Student")
        roll = profile.roll_number if profile else "N/A"
        dept = profile.department if profile else "N/A"
        actual = profile.placement_status if profile else "Unknown"
        mv_name = pred.model_version.version if pred.model_version else "production-active"

        if search:
            s_low = search.lower()
            if s_low not in name.lower() and s_low not in roll.lower() and s_low not in dept.lower():
                continue

        results.append(
            AdminPredictionListItem(
                id=pred.id,
                student_id=profile.id if profile else None,
                student_name=name,
                roll_number=roll,
                department=dept,
                predicted_outcome=pred.predicted_outcome,
                placement_probability=pred.placement_probability,
                actual_outcome=actual,
                model_version=mv_name,
                created_at=pred.created_at,
            )
        )

    return results


def _build_response_object(record: Prediction, result: Dict[str, Any]) -> PredictionResponse:
    """Builds a complete PredictionResponse schema instance."""
    input_dict = {}
    if record.input_features or record.input_features_json:
        try:
            input_dict = json.loads(record.input_features or record.input_features_json or "{}")
        except Exception:
            input_dict = {}

    # Feature performance scores: from result or computed from input_dict
    raw_scores = result.get("feature_scores")
    if not raw_scores and input_dict:
        raw_scores = compute_feature_scores(input_dict)
    elif not raw_scores:
        raw_scores = []

    score_items = [
        FeaturePerformanceScore(
            feature=fs.get("feature", ""),
            label=fs.get("label", ""),
            raw_value=fs.get("raw_value"),
            raw_display=fs.get("raw_display", ""),
            score=fs.get("score"),
            status=fs.get("status", "Unavailable"),
            color=fs.get("color", "gray"),
            is_scorable=fs.get("is_scorable", True),
            explanation=fs.get("explanation", ""),
        )
        for fs in raw_scores
    ]

    score_lookup = {item.feature: item for item in score_items if item.score is not None}

    raw_shap = result.get("shap_contributions", [])
    shap_items = []
    for c in raw_shap:
        feat = c.get("feature", "")
        contrib = float(c.get("contribution", 0.0))
        direction = c.get("direction") or ("positive" if contrib >= 0 else "negative")
        base_f = feat.split("_")[0]
        linked_fs = score_lookup.get(feat) or score_lookup.get(base_f)
        feat_score = c.get("feature_score") or (linked_fs.score if linked_fs else None)
        
        explanation = c.get("explanation")
        if not explanation:
            if contrib > 0:
                explanation = f"Pushes prediction towards 'Placed' (+{abs(contrib):.4f}) relative to cohort baseline."
            elif contrib < 0:
                explanation = f"Pushes prediction towards 'Not Placed' (-{abs(contrib):.4f}) relative to cohort baseline."
            else:
                explanation = "Neutral impact on predicted outcome relative to cohort baseline."

        shap_items.append(
            ShapContribution(
                feature=feat,
                label=c.get("label") or _get_readable_label(feat),
                value=c.get("value"),
                contribution=contrib,
                direction=direction,
                feature_score=feat_score,
                explanation=explanation,
            )
        )

    raw_recs = result.get("recommendations", [])
    rec_items = [
        Recommendation(
            feature=r.get("feature"),
            title=r.get("title") or r.get("area", "Advice"),
            area=r.get("area") or r.get("title", "Advice"),
            suggestion=r.get("suggestion") or r.get("message", ""),
            message=r.get("message") or r.get("suggestion", ""),
            priority=r.get("priority", "medium"),
        )
        for r in raw_recs
    ]

    return PredictionResponse(
        id=record.id,
        prediction_id=record.id,
        model_version=result.get("model_version", "production-active"),
        model_name=result.get("model_name", "Classifier"),
        predicted_outcome=result["predicted_outcome"],
        predicted_class=result["predicted_outcome"],
        placement_probability=result["placement_probability"],
        estimated_probability=result["placement_probability"],
        decision_threshold=float(result.get("decision_threshold", 0.60)),
        explanation_status=result.get("explanation_status", "available"),
        shap_contributions=shap_items,
        feature_scores=score_items,
        recommendations=rec_items,
        created_at=record.created_at or datetime.utcnow(),
    )
