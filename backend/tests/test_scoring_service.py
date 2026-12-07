"""
test_scoring_service.py
=======================
Unit tests for the 0-100 normalized feature performance scoring service.
Verifies benchmark thresholds, color codes, missing data handling, and range bounds.
"""

import pytest
from app.services.scoring_service import compute_feature_scores, SCORE_THRESHOLDS


def test_scoring_thresholds_definition():
    """Confirms defined benchmark thresholds: Strong >= 75, Moderate >= 50, Needs Improvement < 50."""
    assert SCORE_THRESHOLDS["STRONG"] == 75.0
    assert SCORE_THRESHOLDS["MODERATE"] == 50.0


def test_strong_cgpa_renders_green():
    """Strong CGPA (e.g. 8.8/10 -> 88/100) must render green and Strong."""
    data = {
        "cgpa": 8.8,
        "mba_p": 80.0,
        "etest_p": 85.0,
        "workex": "Yes",
    }
    scores = compute_feature_scores(data)
    cgpa_item = next(s for s in scores if s["feature"] == "degree_p")
    
    assert cgpa_item["score"] == 88.0
    assert cgpa_item["status"] == "Strong"
    assert cgpa_item["color"] == "green"
    assert "8.80/10" in cgpa_item["raw_display"]


def test_low_communication_renders_red():
    """Low communication score (e.g. 42/100) must render red and Needs Improvement."""
    data = {
        "mba_p": 42.0,
        "etest_p": 81.0,
        "degree_p": 88.0,
        "workex": "Yes",
    }
    scores = compute_feature_scores(data)
    comm_item = next(s for s in scores if s["feature"] == "mba_p")
    
    assert comm_item["score"] == 42.0
    assert comm_item["status"] == "Needs Improvement"
    assert comm_item["color"] == "red"
    assert "42/100" in comm_item["raw_display"]


def test_intermediate_score_renders_amber():
    """Score in [50, 75) must render amber and Moderate."""
    data = {
        "etest_p": 62.5,
        "mba_p": 55.0,
        "degree_p": 70.0,
    }
    scores = compute_feature_scores(data)
    apt_item = next(s for s in scores if s["feature"] == "etest_p")
    
    assert apt_item["score"] == 62.5
    assert apt_item["status"] == "Moderate"
    assert apt_item["color"] == "amber"


def test_missing_data_renders_unavailable_not_zero():
    """Missing communication or backlog score must render as Unavailable with score=None, NOT zero."""
    data = {
        "degree_p": 75.0,
        # communication / mba_p and backlogs omitted
    }
    scores = compute_feature_scores(data)
    comm_item = next(s for s in scores if s["feature"] == "mba_p")
    
    assert comm_item["score"] is None
    assert comm_item["status"] == "Unavailable"
    assert comm_item["color"] == "gray"
    assert comm_item["raw_display"] == "Not provided"
    assert comm_item["score"] != 0.0  # Must NEVER be zero when missing


def test_scores_clamped_to_valid_0_100_range():
    """Any outlier or mis-scaled values must be bounded within 0.0 to 100.0."""
    data = {
        "etest_p": 125.0,  # Out of range high
        "mba_p": -15.0,    # Out of range low
        "degree_p": 105.0,
    }
    scores = compute_feature_scores(data)
    etest_item = next(s for s in scores if s["feature"] == "etest_p")
    mba_item = next(s for s in scores if s["feature"] == "mba_p")
    deg_item = next(s for s in scores if s["feature"] == "degree_p")

    assert etest_item["score"] == 100.0
    assert mba_item["score"] == 0.0
    assert deg_item["score"] == 100.0


def test_categorical_features_not_scored():
    """Categorical features (e.g. specialisation, degree_t) must not be assigned arbitrary scores."""
    data = {
        "specialisation": "Mkt&Fin",
        "degree_t": "Sci&Tech",
    }
    scores = compute_feature_scores(data)
    spec_item = next(s for s in scores if s["feature"] == "specialisation")
    deg_t_item = next(s for s in scores if s["feature"] == "degree_t")

    assert spec_item["is_scorable"] is False
    assert spec_item["score"] is None
    assert spec_item["status"] == "Categorical"
    assert "Marketing & Finance" in spec_item["raw_display"]

    assert deg_t_item["is_scorable"] is False
    assert deg_t_item["score"] is None
    assert deg_t_item["status"] == "Categorical"


def test_backlogs_rule_mapping():
    """0 backlogs = 100, 1 backlog = 50, 2 backlogs = 25, 3+ = 10."""
    scores_0 = compute_feature_scores({"active_backlogs": 0})
    b0 = next(s for s in scores_0 if s["feature"] == "active_backlogs")
    assert b0["score"] == 100.0
    assert b0["status"] == "Strong"

    scores_1 = compute_feature_scores({"active_backlogs": 1})
    b1 = next(s for s in scores_1 if s["feature"] == "active_backlogs")
    assert b1["score"] == 50.0
    assert b1["status"] == "Moderate"

    scores_2 = compute_feature_scores({"active_backlogs": 2})
    b2 = next(s for s in scores_2 if s["feature"] == "active_backlogs")
    assert b2["score"] == 25.0
    assert b2["status"] == "Needs Improvement"
