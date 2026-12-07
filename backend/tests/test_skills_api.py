"""
test_skills_api.py - Dedicated automated tests for Technical Skills CRUD, duplicate prevention, and security.
"""

import pytest
from httpx import AsyncClient, ASGITransport
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.database import Base, get_db

TEST_DB_URL = "sqlite:///./test_skills_crud.db"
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
    yield
    Base.metadata.drop_all(bind=test_engine)
    test_engine.dispose()
    import os
    if os.path.exists("./test_skills_crud.db"):
        try:
            os.remove("./test_skills_crud.db")
        except OSError:
            pass


@pytest.mark.asyncio
async def test_add_skill_post_and_duplicate_prevention():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as ac:
        # Register Student 1
        reg1 = await ac.post(
            "/api/v1/auth/register",
            json={
                "email": "skillstudent1@campus.edu",
                "password": "Password123!",
                "full_name": "Student One",
            },
        )
        assert reg1.status_code == 201

        login1 = await ac.post(
            "/api/v1/auth/login",
            json={"email": "skillstudent1@campus.edu", "password": "Password123!"},
        )
        assert login1.status_code == 200
        token1 = login1.json()["access_token"]
        headers1 = {"Authorization": f"Bearer {token1}"}

        # Register Student 2
        reg2 = await ac.post(
            "/api/v1/auth/register",
            json={
                "email": "skillstudent2@campus.edu",
                "password": "Password123!",
                "full_name": "Student Two",
            },
        )
        assert reg2.status_code == 201

        login2 = await ac.post(
            "/api/v1/auth/login",
            json={"email": "skillstudent2@campus.edu", "password": "Password123!"},
        )
        assert login2.status_code == 200
        token2 = login2.json()["access_token"]
        headers2 = {"Authorization": f"Bearer {token2}"}

        # 1. Add skill via POST
        post_resp = await ac.post(
            "/api/v1/students/me/skills",
            headers=headers1,
            json={"name": "FastAPI", "category": "Web", "proficiency": "Advanced"},
        )
        assert post_resp.status_code == 201, post_resp.text
        data = post_resp.json()
        assert data["name"] == "FastAPI"
        assert data["skill_name"] == "FastAPI"
        assert data["category"] == "Web"
        assert data["proficiency"] == "Advanced"
        skill_id = data["id"]

        # 2. Duplicate addition should return 409 Conflict
        dup_resp = await ac.post(
            "/api/v1/students/me/skills",
            headers=headers1,
            json={"name": "fastapi", "category": "Web", "proficiency": "Intermediate"},
        )
        assert dup_resp.status_code == 409, dup_resp.text
        assert "already exists in your profile" in dup_resp.json()["detail"]

        # 3. Empty name should return 422 Unprocessable Entity
        empty_resp = await ac.post(
            "/api/v1/students/me/skills",
            headers=headers1,
            json={"name": "   ", "category": "Web", "proficiency": "Intermediate"},
        )
        assert empty_resp.status_code == 422

        # 4. Adding with skill_name alias should work
        alias_resp = await ac.post(
            "/api/v1/students/me/skills",
            headers=headers1,
            json={"skill_name": "Docker", "category": "Cloud & Tools", "proficiency": "Intermediate"},
        )
        assert alias_resp.status_code == 201
        assert alias_resp.json()["name"] == "Docker"

        # 5. List skills for Student 1
        list_resp = await ac.get("/api/v1/students/me/skills", headers=headers1)
        assert list_resp.status_code == 200
        skills = list_resp.json()
        assert len(skills) == 2
        skill_names = [s["name"] for s in skills]
        assert "FastAPI" in skill_names
        assert "Docker" in skill_names

        # 6. Cross-student isolation: Student 2 should see 0 skills
        list_s2_resp = await ac.get("/api/v1/students/me/skills", headers=headers2)
        assert list_s2_resp.status_code == 200
        assert len(list_s2_resp.json()) == 0

        # 7. Student 2 cannot delete Student 1's skill
        del_unauth = await ac.delete(f"/api/v1/students/me/skills/{skill_id}", headers=headers2)
        assert del_unauth.status_code == 404

        # 8. Student 1 deletes their own skill
        del_resp = await ac.delete(f"/api/v1/students/me/skills/{skill_id}", headers=headers1)
        assert del_resp.status_code == 200

        # 9. Verify deletion in Student 1's list
        list_after_del = await ac.get("/api/v1/students/me/skills", headers=headers1)
        assert len(list_after_del.json()) == 1
        assert list_after_del.json()[0]["name"] == "Docker"
