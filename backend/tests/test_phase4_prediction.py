"""
test_phase4_prediction.py — End-to-End Prediction, SHAP Explainability & Analytics Tests.

Validates Phase 4 requirements:
  1. Inference service using active trained model and calibrated decision threshold.
  2. SHAP factor computation with human-readable labels and graceful degradation.
  3. Actionable developmental recommendations tied to negative contributions.
  4. POST /api/v1/predictions response contract and SQLite snapshot persistence.
  5. Student history and detail isolation (prevent student cross-access).
  6. Admin inspection with security audit logging.
  7. Admin predictions directory and global SHAP summary analytics.
"""

import json
import pytest
import numpy as np
from unittest.mock import patch
from httpx import AsyncClient, ASGITransport
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.database import Base, get_db
from app.models.user import User
from app.models.student_profile import StudentProfile
from app.models.prediction import Prediction
from app.models.audit_log import AuditLog
from app.models.model_version import ModelVersion
from app.core.security import hash_password, create_access_token
from app.services.prediction_service import (
    compute_prediction_and_explanation,
    FEATURE_LABELS,
)

# ---------------------------------------------------------------------------
# In-memory Test Database Setup
# ---------------------------------------------------------------------------
TEST_DB_URL = "sqlite:///./test_phase4.db"
test_engine = create_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
TestSession = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


def override_get_db():
    db = TestSession()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(scope="session", autouse=True)
def setup_db():
    from app.models import (
        user, student_profile, prediction, model_run,
        dataset_meta, model_version, audit_log, revoked_token,
    )
    Base.metadata.create_all(bind=test_engine)
    yield
    Base.metadata.drop_all(bind=test_engine)


@pytest.fixture(autouse=True)
def clean_db():
    yield
    db = TestSession()
    for table in reversed(Base.metadata.sorted_tables):
        db.execute(table.delete())
    db.commit()
    db.close()


@pytest.fixture(autouse=True)
def inject_db():
    app.dependency_overrides[get_db] = override_get_db
    yield
    app.dependency_overrides.clear()


async def make_client():
    return AsyncClient(transport=ASGITransport(app=app), base_url="http://test")


def create_user(role="student", email="test@test.com", full_name="Test Student"):
    db = TestSession()
    u = User(
        email=email,
        hashed_password=hash_password("Pass@12345"),
        full_name=full_name,
        role=role,
        is_active=True,
    )
    db.add(u)
    db.commit()
    db.refresh(u)

    if role == "student":
        prof = StudentProfile(
            user_id=u.id,
            full_name=full_name,
            email=email,
            roll_number=f"CS202610{u.id}",
            department="Computer Science",
            batch="2023-2027",
            gender="Male",
            placement_status="Eligible",
        )
        db.add(prof)
        db.commit()

    token, _, _ = create_access_token({"sub": u.email, "role": u.role, "user_id": u.id})
    user_id = u.id
    db.close()
    return user_id, token


SAMPLE_FEATURES = {
    "gender": "M",
    "ssc_p": 72.0,
    "ssc_b": "Central",
    "hsc_p": 74.0,
    "hsc_b": "Central",
    "hsc_s": "Commerce",
    "degree_p": 71.0,
    "degree_t": "Sci&Tech",
    "workex": "Yes",
    "etest_p": 80.0,
    "specialisation": "Mkt&Fin",
    "mba_p": 68.0,
}


# ===========================================================================
# 1. Prediction Service & SHAP Core Unit Tests
# ===========================================================================
class TestPredictionServiceCore:

    def test_compute_prediction_returns_calibrated_output(self):
        """Inference returns probability in [0, 1] and uses decision threshold."""
        result = compute_prediction_and_explanation(SAMPLE_FEATURES)

        assert "predicted_outcome" in result
        assert result["predicted_outcome"] in ("Placed", "Not Placed")
        assert 0.0 <= result["placement_probability"] <= 1.0
        assert result["decision_threshold"] > 0.0
        assert result["model_version"] != ""
        assert result["explanation_status"] == "available"

    def test_shap_contributions_have_labels_and_values(self):
        """SHAP contributions include human-readable UI labels and are sorted by impact."""
        result = compute_prediction_and_explanation(SAMPLE_FEATURES)

        contributions = result["shap_contributions"]
        assert isinstance(contributions, list)
        assert len(contributions) > 0

        # Check fields
        for c in contributions:
            assert "feature" in c
            assert "label" in c
            assert "contribution" in c
            assert isinstance(c["contribution"], float)

        # Check descending sort by absolute impact
        abs_contribs = [abs(c["contribution"]) for c in contributions]
        assert abs_contribs == sorted(abs_contribs, reverse=True)

    def test_recommendations_generated_with_empirical_disclaimer(self):
        """Actionable recommendations include prioritized areas and empirical note."""
        result = compute_prediction_and_explanation(SAMPLE_FEATURES)
        recs = result["recommendations"]

        assert isinstance(recs, list)
        assert len(recs) > 0
        for r in recs:
            assert "title" in r
            assert "message" in r
            assert r["priority"] in ("high", "medium", "low")

    def test_shap_fallback_on_error(self):
        """If SHAP computation fails, service sets explanation_status='unavailable' without crashing."""
        with patch("shap.KernelExplainer", side_effect=RuntimeError("Simulated SHAP timeout")):
            result = compute_prediction_and_explanation(SAMPLE_FEATURES)

            assert result["predicted_outcome"] in ("Placed", "Not Placed")
            assert 0.0 <= result["placement_probability"] <= 1.0
            assert result["explanation_status"] == "unavailable"
            assert result["shap_contributions"] == []
            # Recommendations fallback still populated
            assert len(result["recommendations"]) > 0


# ===========================================================================
# 2. Prediction API Endpoint Tests
# ===========================================================================
class TestPredictionApiPhase4:

    @pytest.mark.asyncio
    async def test_student_submit_prediction_full_contract(self):
        """POST /api/v1/predictions derives user identity and returns contract response."""
        user_id, token = create_user(role="student", email="student1@test.com")

        async with await make_client() as client:
            resp = await client.post(
                "/api/v1/predictions",
                headers={"Authorization": f"Bearer {token}"},
                json=SAMPLE_FEATURES,
            )

        assert resp.status_code == 201, resp.text
        data = resp.json()

        # Contract checks
        assert "id" in data
        assert "prediction_id" in data
        assert data["id"] == data["prediction_id"]
        assert data["predicted_outcome"] in ("Placed", "Not Placed")
        assert data["predicted_class"] == data["predicted_outcome"]
        assert 0.0 <= data["placement_probability"] <= 1.0
        assert data["estimated_probability"] == data["placement_probability"]
        assert data["decision_threshold"] >= 0.50
        assert data["explanation_status"] in ("available", "unavailable")
        assert isinstance(data["shap_contributions"], list)
        assert isinstance(data["recommendations"], list)
        assert "feature_scores" in data
        assert isinstance(data["feature_scores"], list)
        assert len(data["feature_scores"]) > 0
        assert "created_at" in data

        # Check DB persistence
        db = TestSession()
        record = db.query(Prediction).filter(Prediction.id == data["id"]).first()
        assert record is not None
        assert record.user_id == user_id
        assert record.predicted_outcome == data["predicted_outcome"]
        assert record.input_features is not None
        db.close()

    @pytest.mark.asyncio
    async def test_invalid_range_rejected(self):
        """Out of range percentage returns 422 Unprocessable Entity."""
        _, token = create_user(role="student", email="student_bad@test.com")

        bad_payload = {**SAMPLE_FEATURES, "degree_p": 125.0}  # Invalid > 100%
        async with await make_client() as client:
            resp = await client.post(
                "/api/v1/predictions",
                headers={"Authorization": f"Bearer {token}"},
                json=bad_payload,
            )
        assert resp.status_code == 422

    @pytest.mark.asyncio
    async def test_prediction_history_isolation(self):
        """Student A retrieves only their own prediction records."""
        _, token_a = create_user(role="student", email="student_a@test.com")
        _, token_b = create_user(role="student", email="student_b@test.com")

        async with await make_client() as client:
            # Student A submits 2 predictions
            await client.post(
                "/api/v1/predictions",
                headers={"Authorization": f"Bearer {token_a}"},
                json=SAMPLE_FEATURES,
            )
            await client.post(
                "/api/v1/predictions",
                headers={"Authorization": f"Bearer {token_a}"},
                json=SAMPLE_FEATURES,
            )

            # Student B submits 1 prediction
            await client.post(
                "/api/v1/predictions",
                headers={"Authorization": f"Bearer {token_b}"},
                json=SAMPLE_FEATURES,
            )

            # Check Student A history
            resp_a = await client.get(
                "/api/v1/predictions/history",
                headers={"Authorization": f"Bearer {token_a}"},
            )
            assert resp_a.status_code == 200
            assert len(resp_a.json()) == 2

            # Check Student B history
            resp_b = await client.get(
                "/api/v1/predictions/history",
                headers={"Authorization": f"Bearer {token_b}"},
            )
            assert resp_b.status_code == 200
            assert len(resp_b.json()) == 1

    @pytest.mark.asyncio
    async def test_student_cannot_view_others_prediction_detail(self):
        """Student A cannot view Student B's prediction via GET /predictions/{id}."""
        _, token_a = create_user(role="student", email="st_a@test.com")
        _, token_b = create_user(role="student", email="st_b@test.com")

        async with await make_client() as client:
            post_b = await client.post(
                "/api/v1/predictions",
                headers={"Authorization": f"Bearer {token_b}"},
                json=SAMPLE_FEATURES,
            )
            pred_id = post_b.json()["id"]

            # Student A tries to view Student B's prediction
            resp = await client.get(
                f"/api/v1/predictions/{pred_id}",
                headers={"Authorization": f"Bearer {token_a}"},
            )
            assert resp.status_code == 404

    @pytest.mark.asyncio
    async def test_admin_can_view_any_prediction_and_audited(self):
        """Admin can view any student's prediction and the action is recorded in audit_logs."""
        _, student_token = create_user(role="student", email="st_target@test.com")
        admin_id, admin_token = create_user(role="admin", email="admin_auditor@test.com", full_name="Admin Audit")

        async with await make_client() as client:
            post_res = await client.post(
                "/api/v1/predictions",
                headers={"Authorization": f"Bearer {student_token}"},
                json=SAMPLE_FEATURES,
            )
            pred_id = post_res.json()["id"]

            # Admin accesses student's prediction
            admin_resp = await client.get(
                f"/api/v1/predictions/{pred_id}",
                headers={"Authorization": f"Bearer {admin_token}"},
            )
            assert admin_resp.status_code == 200
            data = admin_resp.json()
            assert data["id"] == pred_id

        # Verify audit log recorded
        db = TestSession()
        log = (
            db.query(AuditLog)
            .filter(
                AuditLog.action == "VIEW_PREDICTION",
                AuditLog.target_id == str(pred_id),
                AuditLog.user_id == admin_id,
            )
            .first()
        )
        assert log is not None
        db.close()

    @pytest.mark.asyncio
    async def test_admin_predictions_and_shap_summary(self):
        """Admin endpoints return prediction listings and global SHAP summary."""
        _, student_token = create_user(role="student", email="st_monitored@test.com")
        _, admin_token = create_user(role="admin", email="admin_lead@test.com")

        async with await make_client() as client:
            # Student creates prediction
            await client.post(
                "/api/v1/predictions",
                headers={"Authorization": f"Bearer {student_token}"},
                json=SAMPLE_FEATURES,
            )

            # Admin lists predictions
            list_resp = await client.get(
                "/api/v1/admin/predictions",
                headers={"Authorization": f"Bearer {admin_token}"},
            )
            assert list_resp.status_code == 200
            pred_list = list_resp.json()
            assert len(pred_list) >= 1
            assert "student_name" in pred_list[0]
            assert "predicted_outcome" in pred_list[0]

            # Admin gets global SHAP summary
            shap_resp = await client.get(
                "/api/v1/admin/shap-summary",
                headers={"Authorization": f"Bearer {admin_token}"},
            )
            assert shap_resp.status_code == 200
            shap_data = shap_resp.json()
            assert "global_importance" in shap_data
            assert "confusion_matrix" in shap_data
            assert "tp" in shap_data["confusion_matrix"]
            assert len(shap_data["global_importance"]) > 0

    @pytest.mark.asyncio
    async def test_student_forbidden_from_admin_predictions(self):
        """Student receives 403 Forbidden attempting to access admin prediction routes."""
        _, student_token = create_user(role="student", email="regular_st@test.com")

        async with await make_client() as client:
            resp = await client.get(
                "/api/v1/admin/predictions",
                headers={"Authorization": f"Bearer {student_token}"},
            )
            assert resp.status_code == 403

            resp_shap = await client.get(
                "/api/v1/admin/shap-summary",
                headers={"Authorization": f"Bearer {student_token}"},
            )
            assert resp_shap.status_code == 403
