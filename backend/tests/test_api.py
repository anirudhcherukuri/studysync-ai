import os
import tempfile
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database.session import Base, get_db
from app.main import app


@pytest.fixture(scope="module")
def client():
    fd, db_path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    test_db_url = f"sqlite:///{db_path}"
    engine = create_engine(test_db_url, connect_args={"check_same_thread": False})
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
    engine.dispose()
    if os.path.exists(db_path):
        os.remove(db_path)


def _register_and_login(client: TestClient, name: str, email: str, password: str = "Pass1234!"):
    res = client.post(
        "/api/auth/register",
        json={
            "full_name": name,
            "email": email,
            "password": password,
            "college": "Test University",
            "degree": "B.S. CS",
            "academic_year": "Junior",
        },
    )
    assert res.status_code == 201, res.text
    data = res.json()
    assert "access_token" in data
    return data["access_token"], data["user"]["id"]


def test_health_check(client: TestClient):
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json()["status"] == "healthy"
    assert res.json()["mode"] == "local"


def test_auth_flow_and_protected_routes(client: TestClient):
    # Unauthenticated request should fail
    assert client.get("/api/profile").status_code == 401

    token, user_id = _register_and_login(client, "Alice Tester", "alice@test.edu")
    headers = {"Authorization": f"Bearer {token}"}

    # Login with valid credentials
    login_res = client.post("/api/auth/login", json={"email": "alice@test.edu", "password": "Pass1234!"})
    assert login_res.status_code == 200
    assert login_res.json()["user"]["id"] == user_id

    # Login with invalid credentials
    bad_login = client.post("/api/auth/login", json={"email": "alice@test.edu", "password": "wrong"})
    assert bad_login.status_code == 401

    # /me & /logout
    me_res = client.get("/api/auth/me", headers=headers)
    assert me_res.status_code == 200
    assert me_res.json()["email"] == "alice@test.edu"

    logout_res = client.post("/api/auth/logout", headers=headers)
    assert logout_res.status_code == 200


def test_profile_and_preferences_management(client: TestClient):
    token, _ = _register_and_login(client, "Bob Builder", "bob@test.edu")
    headers = {"Authorization": f"Bearer {token}"}

    # Update profile
    prof_res = client.put(
        "/api/profile",
        headers=headers,
        json={
            "full_name": "Bob Builder",
            "college": "MIT",
            "degree": "B.S. Computer Science",
            "academic_year": "Senior",
            "bio": "Focused on Python and ML.",
            "avatar_url": "",
            "skills": ["Python", "SQL"],
            "subjects": ["Python", "Machine Learning"],
            "learning_goals": ["Build ML models", "Ace interviews"],
            "skill_level": "Intermediate",
        },
    )
    assert prof_res.status_code == 200
    assert prof_res.json()["completion_percent"] == 100

    # Update preferences
    pref_res = client.put(
        "/api/preferences",
        headers=headers,
        json={
            "subjects": ["Python", "Machine Learning"],
            "learning_goals": ["Build ML models", "Ace interviews"],
            "skill_level": "Intermediate",
            "available_days": ["Monday", "Wednesday", "Friday"],
            "available_slots": ["Evening", "Afternoon"],
            "preferred_group_size": 4,
            "learning_mode": "group",
            "collaboration_style": "project_based",
        },
    )
    assert pref_res.status_code == 200
    assert pref_res.json()["preferred_group_size"] == 4


def test_matching_algorithm_ranking_and_exclusions(client: TestClient):
    # Create 3 users: target user, high match, low match, and rejected user
    t_main, id_main = _register_and_login(client, "Main Student", "main@test.edu")
    t_high, id_high = _register_and_login(client, "High Match", "high@test.edu")
    t_low, id_low = _register_and_login(client, "Low Match", "low@test.edu")
    t_rej, id_rej = _register_and_login(client, "Rejected Match", "rej@test.edu")

    client.put(
        "/api/preferences",
        headers={"Authorization": f"Bearer {t_main}"},
        json={
            "subjects": ["Python", "Machine Learning"],
            "learning_goals": ["Build ML models"],
            "skill_level": "Intermediate",
            "available_days": ["Monday", "Wednesday"],
            "available_slots": ["Evening"],
            "preferred_group_size": 4,
            "learning_mode": "group",
            "collaboration_style": "project_based",
        },
    )
    client.put(
        "/api/preferences",
        headers={"Authorization": f"Bearer {t_high}"},
        json={
            "subjects": ["Python", "Machine Learning"],
            "learning_goals": ["Build ML models"],
            "skill_level": "Intermediate",
            "available_days": ["Monday", "Wednesday"],
            "available_slots": ["Evening"],
            "preferred_group_size": 4,
            "learning_mode": "group",
            "collaboration_style": "project_based",
        },
    )
    client.put(
        "/api/preferences",
        headers={"Authorization": f"Bearer {t_low}"},
        json={
            "subjects": ["Java"],
            "learning_goals": ["Learn Spring Boot"],
            "skill_level": "Beginner",
            "available_days": ["Sunday"],
            "available_slots": ["Morning"],
            "preferred_group_size": 6,
            "learning_mode": "individual",
            "collaboration_style": "structured",
        },
    )
    client.put(
        "/api/preferences",
        headers={"Authorization": f"Bearer {t_rej}"},
        json={
            "subjects": ["Python", "Machine Learning"],
            "learning_goals": ["Build ML models"],
            "skill_level": "Intermediate",
            "available_days": ["Monday", "Wednesday"],
            "available_slots": ["Evening"],
            "preferred_group_size": 4,
            "learning_mode": "group",
            "collaboration_style": "project_based",
        },
    )

    recs = client.get("/api/recommendations", headers={"Authorization": f"Bearer {t_main}"}).json()
    rec_ids = [r["user_id"] for r in recs]
    assert id_main not in rec_ids
    assert len(rec_ids) == len(set(rec_ids))
    assert rec_ids.index(id_high) < rec_ids.index(id_low)

    high_match = next(r for r in recs if r["user_id"] == id_high)
    assert high_match["compatibility_score"] == 100.0
    assert "Python" in high_match["shared_subjects"]

    # Send request from rejected user to main, then main rejects it -> excluded from future recs
    req_res = client.post(
        "/api/collaborations",
        headers={"Authorization": f"Bearer {t_rej}"},
        json={"receiver_id": id_main, "message": "Let's study!"},
    )
    assert req_res.status_code == 201
    req_id = req_res.json()["id"]

    reject_res = client.put(
        f"/api/collaborations/{req_id}",
        headers={"Authorization": f"Bearer {t_main}"},
        json={"status": "rejected"},
    )
    assert reject_res.status_code == 200

    recs_after = client.get("/api/recommendations", headers={"Authorization": f"Bearer {t_main}"}).json()
    assert id_rej not in [r["user_id"] for r in recs_after]


def test_study_groups_crud_join_and_leave(client: TestClient):
    t1, _ = _register_and_login(client, "Group Owner", "owner@test.edu")
    t2, _ = _register_and_login(client, "Group Joiner", "joiner@test.edu")

    create_res = client.post(
        "/api/groups",
        headers={"Authorization": f"Bearer {t1}"},
        json={
            "name": "Python FastAPI Squad",
            "subject": "Python",
            "description": "Building REST APIs together",
            "learning_goal": "Ship a FastAPI backend",
            "skill_level": "Intermediate",
            "max_members": 2,
            "progress_percent": 15.0,
        },
    )
    assert create_res.status_code == 201
    gid = create_res.json()["id"]
    assert create_res.json()["member_count"] == 1

    # Join
    join_res = client.post(f"/api/groups/{gid}/join", headers={"Authorization": f"Bearer {t2}"})
    assert join_res.status_code == 200
    assert join_res.json()["member_count"] == 2
    assert join_res.json()["is_member"] is True

    # Edit group
    edit_res = client.put(
        f"/api/groups/{gid}",
        headers={"Authorization": f"Bearer {t1}"},
        json={"progress_percent": 50.0},
    )
    assert edit_res.status_code == 200
    assert edit_res.json()["progress_percent"] == 50.0

    # Leave
    leave_res = client.post(f"/api/groups/{gid}/leave", headers={"Authorization": f"Bearer {t2}"})
    assert leave_res.status_code == 200
    assert leave_res.json()["member_count"] == 1


def test_collaboration_accept_and_notifications(client: TestClient):
    t1, id1 = _register_and_login(client, "Collab Sender", "sender@test.edu")
    t2, id2 = _register_and_login(client, "Collab Receiver", "receiver@test.edu")

    send_res = client.post(
        "/api/collaborations",
        headers={"Authorization": f"Bearer {t1}"},
        json={"receiver_id": id2, "message": "Want to study SQL?"},
    )
    assert send_res.status_code == 201
    req_id = send_res.json()["id"]

    accept_res = client.put(
        f"/api/collaborations/{req_id}",
        headers={"Authorization": f"Bearer {t2}"},
        json={"status": "accepted"},
    )
    assert accept_res.status_code == 200
    assert accept_res.json()["status"] == "accepted"


def test_sessions_progress_and_study_plan(client: TestClient):
    token, _ = _register_and_login(client, "Planner User", "planner@test.edu")
    headers = {"Authorization": f"Bearer {token}"}

    # Create session
    sess_res = client.post(
        "/api/sessions",
        headers=headers,
        json={
            "title": "SQL Window Functions",
            "subject": "SQL",
            "description": "Practice RANK and LAG",
            "session_date": "2026-12-01",
            "start_time": "18:00",
            "end_time": "19:30",
            "duration_hours": 1.5,
        },
    )
    assert sess_res.status_code == 201
    sid = sess_res.json()["id"]

    # Complete session -> should auto-log progress
    upd_res = client.put(
        f"/api/sessions/{sid}",
        headers=headers,
        json={"status": "completed"},
    )
    assert upd_res.status_code == 200
    assert upd_res.json()["status"] == "completed"

    # Manual progress log
    prog_res = client.post(
        "/api/progress",
        headers=headers,
        json={
            "subject": "Python",
            "hours_logged": 2.0,
            "sessions_completed": 1,
            "goals_completed": 1,
            "notes": "Finished pytest suite",
        },
    )
    assert prog_res.status_code == 201

    summary_res = client.get("/api/progress/summary", headers=headers)
    assert summary_res.status_code == 200
    assert summary_res.json()["total_hours"] == 3.5
    assert summary_res.json()["completed_sessions"] == 2

    # Delete session
    del_res = client.delete(f"/api/sessions/{sid}", headers=headers)
    assert del_res.status_code == 204

    # Local AI Study Plan Generator
    plan_res = client.post(
        "/api/study-plans/generate",
        headers=headers,
        json={
            "subject": "Generative AI",
            "learning_goal": "Build a local RAG assistant",
            "skill_level": "Intermediate",
            "daily_hours": 2.0,
        },
    )
    assert plan_res.status_code == 200
    plan = plan_res.json()
    assert plan["provider"] == "local_rule_based"
    assert len(plan["days"]) == 7
    assert len(plan["milestones"]) >= 3

    # Dashboard check
    dash_res = client.get("/api/dashboard", headers=headers)
    assert dash_res.status_code == 200
    assert dash_res.json()["total_study_hours"] == 3.5
