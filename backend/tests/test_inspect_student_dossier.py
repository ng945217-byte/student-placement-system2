import pytest
import httpx
from app.main import app
from app.core.security import create_access_token
from app.models.user import User
from app.models.student_profile import StudentProfile
from app.models.academic_record import AcademicRecord
from app.models.project import Project
from app.database import SessionLocal

@pytest.mark.asyncio
async def test_inspect_student_and_role_permissions():
    """
    Test suite for:
    1. TPO / Admin role authorized access to /api/v1/admin/students/{id}.
    2. Student forbidden from accessing /api/v1/admin/students/{id} (HTTP 403).
    3. Non-existent student ID returns HTTP 404.
    4. Student with incomplete profile / no prediction loads cleanly with HTTP 200.
    5. Normalization of projects, skills, academics, and prediction history.
    """
    db = SessionLocal()
    admin_user = db.query(User).filter(User.role == "admin").first()
    student_user = db.query(User).filter(User.role == "student").first()

    # Create dummy TPO user if not present
    tpo_user = db.query(User).filter(User.email == "test.tpo@university.edu").first()
    if not tpo_user:
        tpo_user = User(
            email="test.tpo@university.edu",
            full_name="Placement Officer Verma",
            hashed_password="mock_hashed_pw",
            role="tpo",
            is_active=True,
        )
        db.add(tpo_user)
        db.commit()
        db.refresh(tpo_user)

    # Create a student with minimal / incomplete profile (no academics, no predictions)
    inc_student_user = db.query(User).filter(User.email == "incomplete.student@campus.edu").first()
    if not inc_student_user:
        inc_student_user = User(
            email="incomplete.student@campus.edu",
            full_name="Aarav Incomplete",
            hashed_password="mock_hashed_pw",
            role="student",
            is_active=True,
        )
        db.add(inc_student_user)
        db.commit()
        db.refresh(inc_student_user)

    inc_profile = db.query(StudentProfile).filter(StudentProfile.user_id == inc_student_user.id).first()
    if not inc_profile:
        inc_profile = StudentProfile(
            user_id=inc_student_user.id,
            full_name=inc_student_user.full_name,
            email=inc_student_user.email,
            roll_number="INC-101",
            department="Mechanical",
            batch="2024 - 2028",
            phone=None,
            address=None,
        )
        db.add(inc_profile)
        db.commit()
        db.refresh(inc_profile)

    # Tokens
    admin_token, _, _ = create_access_token({"sub": admin_user.email, "role": "admin"})
    tpo_token, _, _ = create_access_token({"sub": tpo_user.email, "role": "tpo"})
    student_token, _, _ = create_access_token({"sub": student_user.email, "role": "student"})
    db.close()

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        # 1. Admin inspects existing student #1
        r_admin = await client.get("/api/v1/admin/students/1", headers={"Authorization": f"Bearer {admin_token}"})
        assert r_admin.status_code == 200, r_admin.text
        data_admin = r_admin.json()
        assert "profile" in data_admin
        assert "skills" in data_admin
        assert "projects" in data_admin
        assert "internships" in data_admin

        # 2. TPO inspects existing student #1
        r_tpo = await client.get("/api/v1/admin/students/1", headers={"Authorization": f"Bearer {tpo_token}"})
        assert r_tpo.status_code == 200, r_tpo.text
        data_tpo = r_tpo.json()
        assert data_tpo["profile"]["full_name"] == data_admin["profile"]["full_name"]

        # 3. Unauthorized student attempt to inspect student dossier
        r_student = await client.get("/api/v1/admin/students/1", headers={"Authorization": f"Bearer {student_token}"})
        assert r_student.status_code == 403, "Student must not be allowed to access admin inspect endpoint"

        # 4. Non-existent student ID returns 404
        r_404 = await client.get("/api/v1/admin/students/99999", headers={"Authorization": f"Bearer {admin_token}"})
        assert r_404.status_code == 404
        assert "not found" in r_404.json()["detail"].lower()

        # 5. Student with incomplete profile information and no prediction history
        r_inc = await client.get(f"/api/v1/admin/students/{inc_profile.id}", headers={"Authorization": f"Bearer {admin_token}"})
        assert r_inc.status_code == 200, r_inc.text
        data_inc = r_inc.json()
        assert data_inc["profile"]["full_name"] == "Aarav Incomplete"
        assert data_inc["latest_prediction"] is None
        assert len(data_inc["predictions"]) == 0
        assert data_inc["profile"]["phone"] is None
        assert data_inc["profile"]["address"] is None
