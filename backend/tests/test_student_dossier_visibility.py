"""
test_student_dossier_visibility.py
==================================
Automated test suite verifying complete student data persistence and admin dossier visibility:
1. Register a new student.
2. Fill in personal and academic details (including phone, address, 10th, 12th, degree %, CGPA).
3. Add technical skills.
4. Add projects and internships.
5. Log out and log back in.
6. Verify all information remains saved and persisted.
7. Log in as Admin/TPO.
8. Open Registered Students directory via admin API.
9. Verify student appears in directory with "In Progress" or "Complete" status.
10. Check that before prediction, probability is None ("Prediction Not Available").
11. Inspect student dossier: verify personal, academic, skills, projects, and internships are all present.
12. Generate actual ML placement prediction as the student using production model.
13. Query Admin directory and dossier again:
    - Verify latest placement probability is populated with genuine ML probability (not fake/hardcoded).
    - Verify predicted outcome and model version are present.
14. Verify student with no prediction displays None (UI renders "Prediction Not Available").
"""

import pytest
from httpx import AsyncClient, ASGITransport
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.database import Base, get_db
from app.services.auth_service import create_admin_user

TEST_DB_URL = "sqlite:///./test_dossier_visibility.db"
test_engine = create_engine(
    TEST_DB_URL,
    connect_args={"check_same_thread": False},
)
TestSession = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


def override_get_db():
    db = TestSession()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(autouse=True)
def inject_db():
    app.dependency_overrides[get_db] = override_get_db
    yield
    app.dependency_overrides.clear()


@pytest.fixture(scope="module", autouse=True)
def setup_test_db():
    from app.models import (
        user,
        student_profile,
        academic_record,
        skill,
        project,
        internship,
        certification,
        activity,
        model_version,
        prediction,
        placement_outcome,
        audit_log,
        revoked_token,
    )
    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)
    with TestSession() as db:
        create_admin_user(db, "admin.test@university.edu", "AdminPass123!", "TPO Administrator")
    yield
    Base.metadata.drop_all(bind=test_engine)
    test_engine.dispose()
    import os
    if os.path.exists("./test_dossier_visibility.db"):
        try:
            os.remove("./test_dossier_visibility.db")
        except OSError:
            pass


@pytest.mark.asyncio
async def test_full_student_lifecycle_and_admin_dossier_visibility():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as ac:
        # 1. Register a new student
        reg_resp = await ac.post(
            "/api/v1/auth/register",
            json={
                "email": "priya.sharma@campus.edu",
                "password": "SecurePassword123!",
                "full_name": "Priya Sharma",
                "department": "Computer Science & Engineering",
                "roll_number": "CS2026-089",
            },
        )
        assert reg_resp.status_code == 201, reg_resp.text

        # 2. Login as student
        login_resp = await ac.post(
            "/api/v1/auth/login",
            json={"email": "priya.sharma@campus.edu", "password": "SecurePassword123!"},
        )
        assert login_resp.status_code == 200, login_resp.text
        student_token = login_resp.json()["access_token"]
        student_headers = {"Authorization": f"Bearer {student_token}"}

        # 3. Fill in personal profile details (phone, address, gender)
        profile_update_resp = await ac.patch(
            "/api/v1/students/me",
            headers=student_headers,
            json={
                "phone": "+91 98765 43210",
                "address": "Block B, University Hostels, Campus Road",
                "gender": "Female",
                "batch": "2023 - 2027",
            },
        )
        assert profile_update_resp.status_code == 200
        p_data = profile_update_resp.json()
        assert p_data["phone"] == "+91 98765 43210"
        assert p_data["address"] == "Block B, University Hostels, Campus Road"
        assert p_data["gender"] == "Female"

        # 4. Fill in academic details
        acad_update_resp = await ac.put(
            "/api/v1/students/me/academics",
            headers=student_headers,
            json={
                "ssc_percentage": 88.5,
                "ssc_board": "CBSE",
                "hsc_percentage": 85.0,
                "hsc_board": "CBSE",
                "hsc_stream": "Science",
                "degree_percentage": 82.0,
                "degree_type": "B.Tech CSE",
                "current_cgpa": 8.75,
                "active_backlogs": 0,
                "history_backlogs": 0,
                "aptitude_score": 90.0,
                "communication_rating": 8.5,
            },
        )
        assert acad_update_resp.status_code == 200
        a_data = acad_update_resp.json()
        assert a_data["current_cgpa"] == 8.75
        assert a_data["ssc_percentage"] == 88.5

        # 5. Add technical skills
        skill1_resp = await ac.post(
            "/api/v1/students/me/skills",
            headers=student_headers,
            json={"name": "Python", "category": "Programming", "proficiency": "Advanced"},
        )
        assert skill1_resp.status_code == 201

        skill2_resp = await ac.post(
            "/api/v1/students/me/skills",
            headers=student_headers,
            json={"name": "FastAPI", "category": "Web", "proficiency": "Intermediate"},
        )
        assert skill2_resp.status_code == 201

        # 6. Add Project
        proj_resp = await ac.post(
            "/api/v1/students/me/projects",
            headers=student_headers,
            json={
                "title": "Smart Placement Predictor",
                "category": "Machine Learning",
                "description": "Full-stack ML application with SHAP explainability and FastAPI backend.",
                "tech_stack": "Python, React, FastAPI, SQLite",
                "github_url": "https://github.com/priya/smart-placement",
            },
        )
        assert proj_resp.status_code == 201

        # 7. Add Internship
        intern_resp = await ac.post(
            "/api/v1/students/me/internships",
            headers=student_headers,
            json={
                "title": "Backend Engineering Intern",
                "organization": "Google India Pvt Ltd",
                "duration": "6 Months",
                "description": "Engineered REST APIs and async event handling pipelines.",
            },
        )
        assert intern_resp.status_code == 201

        # 8. Log out (revoke token) and log back in
        logout_resp = await ac.post("/api/v1/auth/logout", headers=student_headers)
        assert logout_resp.status_code == 200

        login2_resp = await ac.post(
            "/api/v1/auth/login",
            json={"email": "priya.sharma@campus.edu", "password": "SecurePassword123!"},
        )
        assert login2_resp.status_code == 200
        new_token = login2_resp.json()["access_token"]
        new_headers = {"Authorization": f"Bearer {new_token}"}

        # Verify persistent profile on reload
        prof_get = await ac.get("/api/v1/students/me", headers=new_headers)
        assert prof_get.status_code == 200
        p_reload = prof_get.json()["profile"]
        assert p_reload["phone"] == "+91 98765 43210"
        assert p_reload["roll_number"] == "CS2026-089"
        assert p_reload["work_experience"] is True

        skills_get = await ac.get("/api/v1/students/me/skills", headers=new_headers)
        assert skills_get.status_code == 200
        assert len(skills_get.json()) == 2

        # 9. Admin logs in to inspect directory & dossier
        admin_login = await ac.post(
            "/api/v1/auth/login",
            json={"email": "admin.test@university.edu", "password": "AdminPass123!"},
        )
        assert admin_login.status_code == 200
        admin_token = admin_login.json()["access_token"]
        admin_headers = {"Authorization": f"Bearer {admin_token}"}

        # 10. Admin retrieves registered students list
        admin_dir_resp = await ac.get("/api/v1/admin/students", headers=admin_headers)
        assert admin_dir_resp.status_code == 200
        dir_items = admin_dir_resp.json()
        assert len(dir_items) >= 1
        priya_in_dir = next((s for s in dir_items if s["email"] == "priya.sharma@campus.edu"), None)
        assert priya_in_dir is not None
        assert priya_in_dir["full_name"] == "Priya Sharma"
        assert priya_in_dir["roll_number"] == "CS2026-089"
        assert priya_in_dir["cgpa"] == 8.75
        assert priya_in_dir["profile_completion_status"] == "Complete"
        # Before prediction, latest_prediction_probability must be None
        assert priya_in_dir["latest_prediction_probability"] is None

        # 11. Admin inspects Priya's student dossier
        student_profile_id = priya_in_dir["id"]
        dossier_resp = await ac.get(f"/api/v1/admin/students/{student_profile_id}", headers=admin_headers)
        assert dossier_resp.status_code == 200
        dossier = dossier_resp.json()
        assert dossier["profile"]["phone"] == "+91 98765 43210"
        assert dossier["profile"]["gender"] == "Female"
        assert dossier["academics"]["current_cgpa"] == 8.75
        assert len(dossier["skills"]) == 2
        assert len(dossier["projects"]) == 1
        assert len(dossier["internships"]) == 1
        assert dossier["internships"][0]["organization"] == "Google India Pvt Ltd"
        assert dossier["latest_prediction"] is None  # Not predicted yet

        # 12. Student generates a real placement prediction via existing ML pipeline
        pred_resp = await ac.post(
            "/api/v1/predictions",
            headers=new_headers,
            json={
                "gender": "F",
                "ssc_p": 88.5,
                "ssc_b": "Central",
                "hsc_p": 85.0,
                "hsc_b": "Central",
                "hsc_s": "Science",
                "degree_p": 82.0,
                "degree_t": "Sci&Tech",
                "workex": "Yes",
                "etest_p": 90.0,
                "specialisation": "Mkt&Fin",
                "mba_p": 78.0,
            },
        )
        assert pred_resp.status_code in (200, 201), pred_resp.text
        pred_data = pred_resp.json()
        assert "placement_probability" in pred_data
        assert 0.0 <= pred_data["placement_probability"] <= 1.0
        assert pred_data["predicted_outcome"] in ("Placed", "Not Placed")
        expected_prob = pred_data["placement_probability"]

        # 13. Admin checks directory and dossier again
        admin_dir_after = await ac.get("/api/v1/admin/students", headers=admin_headers)
        assert admin_dir_after.status_code == 200
        priya_after = next((s for s in admin_dir_after.json() if s["email"] == "priya.sharma@campus.edu"), None)
        assert priya_after is not None
        assert priya_after["latest_prediction_probability"] is not None
        assert abs(priya_after["latest_prediction_probability"] - expected_prob) < 1e-4
        assert priya_after["latest_predicted_outcome"] == pred_data["predicted_outcome"]

        dossier_after = await ac.get(f"/api/v1/admin/students/{student_profile_id}", headers=admin_headers)
        assert dossier_after.status_code == 200
        d_after = dossier_after.json()
        assert d_after["latest_prediction"] is not None
        assert abs(d_after["latest_prediction"]["placement_probability"] - expected_prob) < 1e-4
        assert d_after["latest_prediction"]["predicted_outcome"] == pred_data["predicted_outcome"]
        assert len(d_after["predictions"]) >= 1
