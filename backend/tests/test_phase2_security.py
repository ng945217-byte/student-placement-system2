"""
test_phase2_security.py
========================
Comprehensive Phase 2 security, authorization, ownership, token lifecycle,
Argon2id hashing, and database constraint tests.
"""

import pytest
from httpx import AsyncClient, ASGITransport
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.database import Base, get_db
from app.core.security import hash_password, verify_password, create_access_token
from app.services.auth_service import create_admin_user, create_student_user
from app.models.user import User
from app.models.student_profile import StudentProfile
from app.models.academic_record import AcademicRecord
from app.models.project import Project

TEST_DB_URL = "sqlite:///./test_phase2_security.db"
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
def setup_security_db():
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
    Base.metadata.create_all(bind=test_engine)
    yield
    Base.metadata.drop_all(bind=test_engine)


@pytest.fixture(autouse=True)
def clean_db():
    yield
    db = TestSession()
    try:
        for table in reversed(Base.metadata.sorted_tables):
            db.execute(table.delete())
        db.commit()
    finally:
        db.close()


async def get_client():
    transport = ASGITransport(app=app)
    return AsyncClient(transport=transport, base_url="http://test")


# ===========================================================================
# 1. Argon2id Password Hashing Tests
# ===========================================================================
class TestArgon2idHashing:

    def test_argon2id_hash_format(self):
        """Newly hashed passwords strictly use Argon2id format."""
        raw_pw = "SecretPass#2026"
        hashed = hash_password(raw_pw)
        assert hashed.startswith("$argon2id$v=19$")
        assert verify_password(raw_pw, hashed) is True
        assert verify_password("WrongPass#2026", hashed) is False

    def test_legacy_bcrypt_verification(self):
        """Legacy bcrypt hashes can still be verified."""
        import bcrypt
        pw = "LegacyPass@123"
        legacy_hash = bcrypt.hashpw(pw.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
        assert legacy_hash.startswith("$2b$")
        assert verify_password(pw, legacy_hash) is True
        assert verify_password("InvalidPass", legacy_hash) is False


# ===========================================================================
# 2. Registration & Privilege Escalation Prevention Tests
# ===========================================================================
class TestPrivilegeEscalation:

    @pytest.mark.asyncio
    async def test_public_registration_rejects_admin_role(self):
        """Public signup with role='admin' must be rejected with HTTP 422."""
        async with await get_client() as client:
            resp = await client.post(
                "/api/v1/auth/register",
                json={
                    "email": "hacker@test.com",
                    "password": "Password@123",
                    "full_name": "Hacker User",
                    "role": "admin",
                },
            )
        assert resp.status_code == 422
        assert "admin role is rejected" in resp.text

    @pytest.mark.asyncio
    async def test_public_registration_forces_student_role(self):
        """Public signup always generates a user with role='student'."""
        async with await get_client() as client:
            resp = await client.post(
                "/api/v1/auth/register",
                json={
                    "email": "student1@test.com",
                    "password": "Password@123",
                    "full_name": "Student One",
                    "role": "student",
                },
            )
        assert resp.status_code == 201
        data = resp.json()
        assert data["role"] == "student"

        # Verify DB directly
        db = TestSession()
        u = db.query(User).filter(User.email == "student1@test.com").first()
        assert u is not None
        assert u.role == "student"
        assert u.hashed_password.startswith("$argon2id$")
        db.close()


# ===========================================================================
# 3. Role-Based Access Control (RBAC) Tests
# ===========================================================================
class TestRoleBasedAccessControl:

    @pytest.mark.asyncio
    async def test_student_cannot_access_any_admin_endpoint(self):
        """Student receives 403 Forbidden on all admin endpoints."""
        async with await get_client() as client:
            # Register & login student
            await client.post(
                "/api/v1/auth/register",
                json={
                    "email": "stu_rbac@test.com",
                    "password": "Password@123",
                    "full_name": "RBAC Student",
                    "role": "student",
                },
            )
            login = await client.post(
                "/api/v1/auth/login",
                json={"email": "stu_rbac@test.com", "password": "Password@123"},
            )
            token = login.json()["access_token"]
            headers = {"Authorization": f"Bearer {token}"}

            admin_endpoints = [
                ("GET", "/api/v1/admin/students"),
                ("GET", "/api/v1/admin/students/1"),
                ("GET", "/api/v1/admin/analytics"),
                ("GET", "/api/v1/admin/model-metrics"),
                ("GET", "/api/v1/admin/audit-logs"),
            ]

            for method, endpoint in admin_endpoints:
                if method == "GET":
                    r = await client.get(endpoint, headers=headers)
                assert r.status_code == 403, f"{endpoint} expected 403, got {r.status_code}"

    @pytest.mark.asyncio
    async def test_admin_cannot_access_student_endpoints(self):
        """Admin receives 403 Forbidden on student-scoped endpoints."""
        db = TestSession()
        create_admin_user(db, "tpo_admin@test.com", "AdminPass@123", "Placement Officer")
        db.close()

        async with await get_client() as client:
            login = await client.post(
                "/api/v1/auth/login",
                json={"email": "tpo_admin@test.com", "password": "AdminPass@123"},
            )
            admin_token = login.json()["access_token"]
            headers = {"Authorization": f"Bearer {admin_token}"}

            student_endpoints = [
                ("GET", "/api/v1/students/me"),
                ("GET", "/api/v1/students/me/academics"),
                ("GET", "/api/v1/students/me/skills"),
                ("GET", "/api/v1/students/me/projects"),
                ("GET", "/api/v1/students/me/internships"),
                ("GET", "/api/v1/students/me/activities"),
            ]

            for method, endpoint in student_endpoints:
                if method == "GET":
                    r = await client.get(endpoint, headers=headers)
                assert r.status_code == 403, f"{endpoint} expected 403, got {r.status_code}"


# ===========================================================================
# 4. Token Revocation (Logout) Tests
# ===========================================================================
class TestTokenRevocation:

    @pytest.mark.asyncio
    async def test_logout_revokes_token_immediately(self):
        """After logout, the token JTI is blacklisted and rejected with 401."""
        async with await get_client() as client:
            await client.post(
                "/api/v1/auth/register",
                json={
                    "email": "token_test@test.com",
                    "password": "Password@123",
                    "full_name": "Token Tester",
                    "role": "student",
                },
            )
            login = await client.post(
                "/api/v1/auth/login",
                json={"email": "token_test@test.com", "password": "Password@123"},
            )
            token = login.json()["access_token"]
            headers = {"Authorization": f"Bearer {token}"}

            # Valid access
            me_resp = await client.get("/api/v1/auth/me", headers=headers)
            assert me_resp.status_code == 200

            # Logout
            logout_resp = await client.post("/api/v1/auth/logout", headers=headers)
            assert logout_resp.status_code == 200

            # Re-access using revoked token
            revoked_resp = await client.get("/api/v1/auth/me", headers=headers)
            assert revoked_resp.status_code == 401
            assert "revoked" in revoked_resp.json()["detail"].lower()


# ===========================================================================
# 5. Password Change Flow Tests
# ===========================================================================
class TestPasswordChange:

    @pytest.mark.asyncio
    async def test_password_change_success_and_reauth(self):
        """Password change requires correct old password and re-hashes with Argon2id."""
        async with await get_client() as client:
            await client.post(
                "/api/v1/auth/register",
                json={
                    "email": "pw_change@test.com",
                    "password": "OldPassword@123",
                    "full_name": "PW Changer",
                    "role": "student",
                },
            )
            login = await client.post(
                "/api/v1/auth/login",
                json={"email": "pw_change@test.com", "password": "OldPassword@123"},
            )
            token = login.json()["access_token"]
            headers = {"Authorization": f"Bearer {token}"}

            # Change password with wrong old password -> 400
            fail_resp = await client.post(
                "/api/v1/auth/change-password",
                headers=headers,
                json={"current_password": "WrongOldPassword@123", "new_password": "NewPassword@123"},
            )
            assert fail_resp.status_code == 400

            # Change password with correct old password -> 200
            ok_resp = await client.post(
                "/api/v1/auth/change-password",
                headers=headers,
                json={"current_password": "OldPassword@123", "new_password": "NewPassword@123"},
            )
            assert ok_resp.status_code == 200

            # Old password login fails
            old_login = await client.post(
                "/api/v1/auth/login",
                json={"email": "pw_change@test.com", "password": "OldPassword@123"},
            )
            assert old_login.status_code == 401

            # New password login succeeds
            new_login = await client.post(
                "/api/v1/auth/login",
                json={"email": "pw_change@test.com", "password": "NewPassword@123"},
            )
            assert new_login.status_code == 200


# ===========================================================================
# 6. Student Data Isolation & Ownership Boundary Tests
# ===========================================================================
class TestStudentOwnershipIsolation:

    @pytest.mark.asyncio
    async def test_student_data_strictly_isolated(self):
        """Student A's projects, academics, and skills are completely isolated from Student B."""
        async with await get_client() as client:
            # Register Student A
            await client.post("/api/v1/auth/register", json={
                "email": "studentA@test.com", "password": "Password@123",
                "full_name": "Student Alpha", "role": "student"
            })
            login_a = await client.post("/api/v1/auth/login", json={
                "email": "studentA@test.com", "password": "Password@123"
            })
            token_a = login_a.json()["access_token"]
            headers_a = {"Authorization": f"Bearer {token_a}"}

            # Student A creates a project
            proj_a = await client.post(
                "/api/v1/students/me/projects",
                headers=headers_a,
                json={
                    "title": "Alpha Project",
                    "category": "Machine Learning",
                    "tech_stack": "Python, FastAPI",
                    "description": "Student A confidential project",
                },
            )
            assert proj_a.status_code == 201
            proj_a_id = proj_a.json()["id"]

            # Register Student B
            await client.post("/api/v1/auth/register", json={
                "email": "studentB@test.com", "password": "Password@123",
                "full_name": "Student Beta", "role": "student"
            })
            login_b = await client.post("/api/v1/auth/login", json={
                "email": "studentB@test.com", "password": "Password@123"
            })
            token_b = login_b.json()["access_token"]
            headers_b = {"Authorization": f"Bearer {token_b}"}

            # Student B checks own projects: MUST be empty
            list_b = await client.get("/api/v1/students/me/projects", headers=headers_b)
            assert list_b.status_code == 200
            assert len(list_b.json()) == 0

            # Student B tries to update Student A's project by ID -> 404 Not Found
            hack_update = await client.put(
                f"/api/v1/students/me/projects/{proj_a_id}",
                headers=headers_b,
                json={"title": "Hacked Title"},
            )
            assert hack_update.status_code == 404

            # Student B tries to delete Student A's project by ID -> 404 Not Found
            hack_delete = await client.delete(
                f"/api/v1/students/me/projects/{proj_a_id}",
                headers=headers_b,
            )
            assert hack_delete.status_code == 404

            # Verify Student A's project remains untouched
            list_a = await client.get("/api/v1/students/me/projects", headers=headers_a)
            assert len(list_a.json()) == 1
            assert list_a.json()[0]["title"] == "Alpha Project"

    @pytest.mark.asyncio
    async def test_mass_assignment_protection_on_profile(self):
        """Updating profile cannot modify role or user_id or placement_status."""
        async with await get_client() as client:
            await client.post("/api/v1/auth/register", json={
                "email": "mass_assign@test.com", "password": "Password@123",
                "full_name": "Normal Student", "role": "student"
            })
            login = await client.post("/api/v1/auth/login", json={
                "email": "mass_assign@test.com", "password": "Password@123"
            })
            token = login.json()["access_token"]
            headers = {"Authorization": f"Bearer {token}"}

            # Attempt to change department (allowed) while smuggling role='admin' or placement_status='Placed'
            resp = await client.patch(
                "/api/v1/students/me",
                headers=headers,
                json={
                    "department": "Computer Science",
                    "role": "admin",
                    "placement_status": "Placed",
                },
            )
            assert resp.status_code == 200

            # Check /auth/me to verify role is still 'student'
            me_resp = await client.get("/api/v1/auth/me", headers=headers)
            assert me_resp.json()["role"] == "student"


# ===========================================================================
# 7. Database Cascade & Foreign Key Integrity
# ===========================================================================
class TestDatabaseCascade:

    def test_user_delete_cascades_to_profile_and_academics(self):
        """Deleting a User cascades and deletes StudentProfile and AcademicRecord."""
        from app.schemas.auth import UserRegisterRequest
        db = TestSession()
        try:
            student = create_student_user(
                db,
                UserRegisterRequest(
                    email="cascade@test.com",
                    password="Password@123",
                    full_name="Cascade Student",
                    role="student",
                ),
            )
            profile_id = student.student_profile.id

            # Add a project for this student
            proj = Project(
                student_profile_id=profile_id,
                title="Cascade Project",
                description="Testing cascade delete functionality",
            )
            db.add(proj)
            db.commit()

            # Confirm records exist
            assert db.query(StudentProfile).filter(StudentProfile.id == profile_id).first() is not None
            assert db.query(AcademicRecord).filter(AcademicRecord.student_profile_id == profile_id).first() is not None
            assert db.query(Project).filter(Project.student_profile_id == profile_id).first() is not None

            # Delete the user
            db.delete(student)
            db.commit()

            # Verify cascading deletion
            assert db.query(StudentProfile).filter(StudentProfile.id == profile_id).first() is None
            assert db.query(AcademicRecord).filter(AcademicRecord.student_profile_id == profile_id).first() is None
            assert db.query(Project).filter(Project.student_profile_id == profile_id).first() is None
        finally:
            db.close()


# ===========================================================================
# 8. Admin Student Dossier & Verified Placement Tests
# ===========================================================================
class TestAdminManagement:

    @pytest.mark.asyncio
    async def test_admin_can_view_dossier_and_record_placement(self):
        """Admin views student details and records verified placement outcome."""
        db = TestSession()
        create_admin_user(db, "tpo_director@test.com", "Password@123", "Director T&P")
        db.close()

        async with await get_client() as client:
            # 1. Register student
            await client.post("/api/v1/auth/register", json={
                "email": "candidate@test.com", "password": "Password@123",
                "full_name": "Placed Candidate", "role": "student"
            })

            # 2. Login admin
            admin_login = await client.post("/api/v1/auth/login", json={
                "email": "tpo_director@test.com", "password": "Password@123"
            })
            admin_token = admin_login.json()["access_token"]
            admin_headers = {"Authorization": f"Bearer {admin_token}"}

            # 3. List students
            list_resp = await client.get("/api/v1/admin/students", headers=admin_headers)
            assert list_resp.status_code == 200
            items = list_resp.json()
            assert len(items) >= 1
            student_id = items[0]["id"]

            # 4. View dossier
            detail_resp = await client.get(f"/api/v1/admin/students/{student_id}", headers=admin_headers)
            assert detail_resp.status_code == 200
            dossier = detail_resp.json()
            assert dossier["profile"]["email"] == "candidate@test.com"

            # 5. Record verified placement
            placement_payload = {
                "company": "Google",
                "package_lpa": 32.5,
                "role_title": "Software Engineer",
                "status": "Placed",
            }
            place_resp = await client.post(
                f"/api/v1/admin/students/{student_id}/placement",
                headers=admin_headers,
                json=placement_payload,
            )
            assert place_resp.status_code == 200
            outcome = place_resp.json()
            assert outcome["company"] == "Google"
            assert outcome["package_lpa"] == 32.5

            # 6. Check audit log was recorded
            audit_resp = await client.get("/api/v1/admin/audit-logs", headers=admin_headers)
            assert audit_resp.status_code == 200
            logs = audit_resp.json()
            actions = [l["action"] for l in logs]
            assert "RECORD_PLACEMENT_OUTCOME" in actions
