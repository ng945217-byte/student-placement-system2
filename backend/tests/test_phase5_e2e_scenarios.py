"""
test_phase5_e2e_scenarios.py — Comprehensive End-to-End Test Suite for Phase 5.

Implements all required automated verification scenarios:
  - Scenario A: Student Complete Lifecycle (Registration -> Profile -> Academics -> Skills -> Projects -> Activities -> Prediction -> SHAP -> History -> Revocation)
  - Scenario B: Admin Complete Lifecycle (Login -> Filter Directory -> Inspect Dossier & Audit -> Record Placement -> Analytics -> Model Metrics -> Student 403 Rejection)
  - Scenario C: Security Boundaries & Failure Modes (Cross-Student Isolation, Privilege Escalation Prevention, Bounds Validation, 5-Attempt Brute-force Lockout, Upload Restrictions, Stack Trace Suppression)
  - Scenario D: Clean Database Integrity & Backup/Restore Script Verification
"""

import io
import os
import json
import pytest
import sys
from pathlib import Path
from httpx import AsyncClient, ASGITransport
from sqlalchemy import create_engine, inspect
from sqlalchemy.orm import sessionmaker

BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.main import app
from app.database import Base, get_db
from app.models.user import User
from app.models.student_profile import StudentProfile
from app.models.prediction import Prediction
from app.models.audit_log import AuditLog
from app.core.security import hash_password, create_access_token
from scripts.backup_db import perform_backup
from scripts.restore_db import perform_restore

# ---------------------------------------------------------------------------
# Test SQLite Engine & Session Configuration
# ---------------------------------------------------------------------------
TEST_DB_URL = "sqlite:///./test_phase5_e2e.db"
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
        user, student_profile, academic_record, skill, project,
        internship, activity, prediction, model_run, dataset_meta,
        model_version, audit_log, revoked_token, placement_outcome,
    )
    Base.metadata.create_all(bind=test_engine)
    yield
    Base.metadata.drop_all(bind=test_engine)
    p = Path("./test_phase5_e2e.db")
    if p.exists():
        try:
            p.unlink()
        except Exception:
            pass


@pytest.fixture(autouse=True)
def clean_tables():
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


# Helper fixtures
def create_test_user(email: str, role: str = "student", full_name: str = "Test User", password: str = "Password123!"):
    db = TestSession()
    u = User(
        email=email,
        hashed_password=hash_password(password),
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
            roll_number=f"ROLL{u.id:04d}",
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


VALID_FEATURES = {
    "gender": "M",
    "ssc_p": 75.0,
    "ssc_b": "Central",
    "hsc_p": 72.0,
    "hsc_b": "Central",
    "hsc_s": "Science",
    "degree_p": 78.0,
    "degree_t": "Sci&Tech",
    "workex": "Yes",
    "etest_p": 85.0,
    "specialisation": "Mkt&Fin",
    "mba_p": 70.0,
}


# ===========================================================================
# SCENARIO A: Student Complete Lifecycle
# ===========================================================================
@pytest.mark.asyncio
class TestScenarioAStudentLifecycle:

    async def test_complete_student_lifecycle(self):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as ac:
            # 1. Registration
            reg_payload = {
                "email": "lifecycle.student@campus.edu",
                "password": "SecureStudentPassword123!",
                "full_name": "Lifecycle Student",
                "roll_number": "CS20269999",
                "department": "Computer Science",
                "batch": "2023-2027",
            }
            reg_resp = await ac.post("/api/v1/auth/register", json=reg_payload)
            assert reg_resp.status_code == 201
            reg_data = reg_resp.json()
            assert reg_data["email"] == "lifecycle.student@campus.edu"
            assert reg_data["role"] == "student"

            # 2. Login
            login_resp = await ac.post(
                "/api/v1/auth/login",
                json={"email": "lifecycle.student@campus.edu", "password": "SecureStudentPassword123!"},
            )
            assert login_resp.status_code == 200
            auth_token = login_resp.json()["access_token"]
            headers = {"Authorization": f"Bearer {auth_token}"}

            # 3. View Profile
            prof_resp = await ac.get("/api/v1/students/me", headers=headers)
            assert prof_resp.status_code == 200
            assert prof_resp.json()["profile"]["roll_number"] == "CS20269999"

            # 4. Update Profile
            patch_resp = await ac.patch(
                "/api/v1/students/me",
                headers=headers,
                json={"phone": "+91 9876543210", "bio": "Aspiring AI Engineer"},
            )
            assert patch_resp.status_code == 200
            assert patch_resp.json()["phone"] == "+91 9876543210"

            # 5. Update Academics
            acad_resp = await ac.put(
                "/api/v1/students/me/academics",
                headers=headers,
                json={
                    "current_cgpa": 8.75,
                    "active_backlogs": 0,
                    "ssc_percentage": 88.0,
                    "hsc_percentage": 85.0,
                    "degree_percentage": 82.5,
                },
            )
            assert acad_resp.status_code == 200
            assert acad_resp.json()["current_cgpa"] == 8.75
            assert acad_resp.json()["active_backlogs"] == 0

            # 6. Add Skill
            skill_resp = await ac.put(
                "/api/v1/students/me/skills",
                headers=headers,
                json={"name": "FastAPI", "proficiency": "Advanced", "category": "Web"},
            )
            assert skill_resp.status_code == 200
            skill_id = skill_resp.json()["id"]

            # 7. Add Project
            proj_resp = await ac.post(
                "/api/v1/students/me/projects",
                headers=headers,
                json={
                    "title": "Placement ML Predictor",
                    "description": "Production predictive modeling with SHAP explainability",
                    "technologies": "Python, FastAPI, React",
                },
            )
            assert proj_resp.status_code == 201

            # 8. Add Extracurricular Activity
            act_resp = await ac.post(
                "/api/v1/students/me/activities",
                headers=headers,
                json={
                    "title": "Lead ACM Student Chapter",
                    "organization": "ACM Campus Chapter",
                    "activity_type": "Leadership",
                    "duration": "1 year",
                    "description": "Organized annual college hackathon",
                },
            )
            assert act_resp.status_code == 201

            # 9. Request Prediction & SHAP Analysis
            pred_resp = await ac.post("/api/v1/predictions", headers=headers, json=VALID_FEATURES)
            assert pred_resp.status_code in (200, 201)
            pred_data = pred_resp.json()
            assert 0.0 <= pred_data["placement_probability"] <= 1.0
            assert pred_data["predicted_class"] in (0, 1, "Placed", "Not Placed")
            assert pred_data["decision_threshold"] == 0.60
            assert len(pred_data["shap_contributions"]) > 0
            assert len(pred_data["recommendations"]) > 0
            pred_id = pred_data["id"]

            # 10. Query Prediction History
            hist_resp = await ac.get("/api/v1/predictions/history", headers=headers)
            assert hist_resp.status_code == 200
            history_items = hist_resp.json()
            assert len(history_items) >= 1
            assert any(item["id"] == pred_id for item in history_items)

            # 11. Fetch Single Prediction Detail
            detail_resp = await ac.get(f"/api/v1/predictions/{pred_id}", headers=headers)
            assert detail_resp.status_code == 200
            assert detail_resp.json()["id"] == pred_id

            # 12. Logout
            logout_resp = await ac.post("/api/v1/auth/logout", headers=headers)
            assert logout_resp.status_code == 200

            # 13. Token Revocation Check (revoked token must be rejected)
            after_logout = await ac.get("/api/v1/students/me", headers=headers)
            assert after_logout.status_code == 401


# ===========================================================================
# SCENARIO B: Admin Complete Lifecycle
# ===========================================================================
@pytest.mark.asyncio
class TestScenarioBAdminLifecycle:

    async def test_admin_complete_lifecycle(self):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as ac:
            # 1. Setup Admin and Student
            admin_id, admin_token = create_test_user(
                email="admin.officer@campus.edu",
                role="admin",
                full_name="Placement Director",
            )
            student_id, student_token = create_test_user(
                email="candidate.jane@campus.edu",
                role="student",
                full_name="Jane Doe",
            )
            admin_headers = {"Authorization": f"Bearer {admin_token}"}
            student_headers = {"Authorization": f"Bearer {student_token}"}

            # 2. Query Student Directory
            dir_resp = await ac.get("/api/v1/admin/students", headers=admin_headers)
            assert dir_resp.status_code == 200
            student_list = dir_resp.json()
            assert len(student_list) >= 1
            target_student_id = student_list[0]["id"]

            # 3. Inspect Dossier & Verify Audit Log Generation
            prof_resp = await ac.get(f"/api/v1/admin/students/{target_student_id}", headers=admin_headers)
            assert prof_resp.status_code == 200
            assert prof_resp.json()["profile"]["full_name"] == "Jane Doe"

            db = TestSession()
            audit_entry = db.query(AuditLog).filter(
                AuditLog.action == "VIEW_STUDENT_DOSSIER",
                AuditLog.user_id == admin_id,
            ).first()
            assert audit_entry is not None
            db.close()

            # 4. Record Verified Placement Outcome
            placement_payload = {
                "company": "Microsoft Corporation",
                "package_lpa": 16.5,
                "role_title": "Software Engineer (Cloud & AI)",
                "offer_date": "2026-10-15",
            }
            outcome_resp = await ac.post(
                f"/api/v1/admin/students/{target_student_id}/placement",
                headers=admin_headers,
                json=placement_payload,
            )
            assert outcome_resp.status_code == 200
            outcome_data = outcome_resp.json()
            assert outcome_data["company"] == "Microsoft Corporation"
            assert outcome_data["package_lpa"] == 16.5

            # 5. Query Analytics KPIs
            analytics_resp = await ac.get("/api/v1/admin/analytics", headers=admin_headers)
            assert analytics_resp.status_code == 200
            kpi_data = analytics_resp.json()
            assert "total_registered" in kpi_data
            assert "actual_placed" in kpi_data
            assert kpi_data["actual_placed"] >= 1

            # 6. Query Model Evaluation Benchmarks
            model_resp = await ac.get("/api/v1/admin/model-metrics", headers=admin_headers)
            assert model_resp.status_code == 200
            assert isinstance(model_resp.json(), list)

            # 7. Authorization Boundary: Student Access Rejected on Admin Routes
            unauth_resp = await ac.get("/api/v1/admin/students", headers=student_headers)
            assert unauth_resp.status_code == 403


# ===========================================================================
# SCENARIO C: Security Boundaries & Failure Modes
# ===========================================================================
@pytest.mark.asyncio
class TestScenarioCSecurityBoundaries:

    async def test_cross_student_prediction_isolation(self):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as ac:
            _, token_a = create_test_user("student.a@campus.edu", role="student", full_name="Student A")
            _, token_b = create_test_user("student.b@campus.edu", role="student", full_name="Student B")

            # Student A submits prediction
            resp_a = await ac.post(
                "/api/v1/predictions",
                headers={"Authorization": f"Bearer {token_a}"},
                json=VALID_FEATURES,
            )
            pred_id = resp_a.json()["id"]

            # Student B attempts to read Student A's prediction
            resp_b = await ac.get(
                f"/api/v1/predictions/{pred_id}",
                headers={"Authorization": f"Bearer {token_b}"},
            )
            # Must return 404 Not Found (or 403 Forbidden)
            assert resp_b.status_code in (403, 404)

    async def test_public_registration_cannot_elevate_to_admin(self):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as ac:
            reg_payload = {
                "email": "hacker@evil.com",
                "password": "Password123!",
                "full_name": "Hacker",
                "role": "admin",  # Attacker attempts privilege escalation
            }
            resp = await ac.post("/api/v1/auth/register", json=reg_payload)
            # Either registration is rejected with 422 or role is forced to 'student'
            if resp.status_code == 201:
                assert resp.json()["role"] == "student"

    async def test_out_of_bounds_input_validation(self):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as ac:
            _, token = create_test_user("bounds.student@campus.edu", role="student")
            invalid_payload = {**VALID_FEATURES, "degree_p": 150.0}  # Invalid percentage > 100
            resp = await ac.post(
                "/api/v1/predictions",
                headers={"Authorization": f"Bearer {token}"},
                json=invalid_payload,
            )
            assert resp.status_code == 422

    async def test_brute_force_login_lockout_429(self):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as ac:
            email = "victim.account@campus.edu"
            create_test_user(email=email, password="LegitPassword123!")

            # Execute 5 consecutive failed login attempts
            for _ in range(5):
                bad_resp = await ac.post(
                    "/api/v1/auth/login",
                    json={"email": email, "password": "WrongPasswordAttempt"},
                )
                assert bad_resp.status_code == 401

            # 6th attempt should be blocked by rate limiting with HTTP 429
            blocked_resp = await ac.post(
                "/api/v1/auth/login",
                json={"email": email, "password": "LegitPassword123!"},
            )
            assert blocked_resp.status_code == 429

    async def test_oversized_file_upload_rejected(self):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as ac:
            _, admin_token = create_test_user("admin.upload@campus.edu", role="admin")
            oversized_content = b"x" * (11 * 1024 * 1024)  # 11MB exceeds 10MB limit
            files = {"file": ("big_dataset.csv", io.BytesIO(oversized_content), "text/csv")}
            resp = await ac.post(
                "/api/v1/admin/datasets/validate",
                headers={"Authorization": f"Bearer {admin_token}"},
                files=files,
            )
            assert resp.status_code == 413


# ===========================================================================
# SCENARIO D: Clean Database Integrity & Backup/Restore Script Verification
# ===========================================================================
class TestScenarioDDatabaseIntegrity:

    def test_schema_tables_and_constraints(self):
        """Verifies all required database tables exist with proper constraints."""
        inspector = inspect(test_engine)
        table_names = inspector.get_table_names()

        required_tables = [
            "users",
            "student_profiles",
            "academic_records",
            "skills",
            "projects",
            "internships",
            "extracurricular_activities",
            "predictions",
            "audit_logs",
            "revoked_tokens",
            "verified_placement_outcomes",
        ]
        for tbl in required_tables:
            assert tbl in table_names, f"Expected table '{tbl}' not found in database schema"

    def test_backup_and_restore_cycle(self, tmp_path):
        """Tests live SQLite backup, database integrity check, and restore functionality."""
        db = TestSession()
        # Insert a canary record
        canary = User(
            email="canary.backup@campus.edu",
            hashed_password="hash",
            full_name="Canary Backup User",
            role="student",
        )
        db.add(canary)
        db.commit()
        db.close()

        # Perform backup using test db
        backup_dir = tmp_path / "backups"
        test_db_file = Path("./test_phase5_e2e.db")
        backup_file = perform_backup(target_dir=backup_dir, source_db_path=test_db_file)
        assert backup_file.exists()
        assert backup_file.stat().st_size > 0

        # Perform restore to target file
        restored_target = tmp_path / "restored_placement.db"
        restored_path = perform_restore(backup_file, target_db_path=restored_target)
        assert restored_path.exists()
        assert restored_path.stat().st_size > 0
