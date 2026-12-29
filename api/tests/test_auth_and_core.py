import secrets

TEST_PASSWORD = secrets.token_urlsafe(20) + "9aA!"
from fastapi.testclient import TestClient


def _register_user(client: TestClient, *, email: str, password: str = TEST_PASSWORD) -> dict:
    response = client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": password, "full_name": "Test User"},
    )
    assert response.status_code == 201, response.text
    return response.json()


def _auth_headers(access_token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {access_token}"}


def test_auth_register_login_refresh_rotation(client: TestClient) -> None:
    register_payload = _register_user(client, email="auth-flow@example.com")
    original_refresh_token = register_payload["tokens"]["refresh_token"]

    login_response = client.post(
        "/api/v1/auth/login",
        json={"email": "auth-flow@example.com", "password": TEST_PASSWORD},
    )
    assert login_response.status_code == 200
    assert login_response.json()["tokens"]["access_token"]

    refresh_response = client.post("/api/v1/auth/refresh", json={"refresh_token": original_refresh_token})
    assert refresh_response.status_code == 200
    rotated_refresh_token = refresh_response.json()["tokens"]["refresh_token"]
    assert rotated_refresh_token != original_refresh_token

    replay_response = client.post("/api/v1/auth/refresh", json={"refresh_token": original_refresh_token})
    assert replay_response.status_code == 401


def test_me_and_settings_endpoints(client: TestClient) -> None:
    register_payload = _register_user(client, email="me-settings@example.com")
    access_token = register_payload["tokens"]["access_token"]
    headers = _auth_headers(access_token)

    me_response = client.get("/api/v1/me", headers=headers)
    assert me_response.status_code == 200
    assert me_response.json()["email"] == "me-settings@example.com"
    assert me_response.json()["subscription_tier"] == "free"

    settings_response = client.get("/api/v1/settings", headers=headers)
    assert settings_response.status_code == 200
    assert settings_response.json()["locale"] == "en"

    update_settings_response = client.put(
        "/api/v1/settings",
        json={"locale": "ar", "timezone": "Africa/Algiers", "preferred_tone": "calm"},
        headers=headers,
    )
    assert update_settings_response.status_code == 200
    assert update_settings_response.json()["locale"] == "ar"


def test_goal_plan_limit_enforced_for_free_tier(client: TestClient) -> None:
    register_payload = _register_user(client, email="plan-limit@example.com")
    access_token = register_payload["tokens"]["access_token"]
    headers = _auth_headers(access_token)

    first_goal = client.post(
        "/api/v1/goals",
        json={"title": "Goal One", "description": "Allowed for Free plan"},
        headers=headers,
    )
    assert first_goal.status_code == 201

    second_goal = client.post(
        "/api/v1/goals",
        json={"title": "Goal Two", "description": "Should exceed Free plan"},
        headers=headers,
    )
    assert second_goal.status_code == 403
    assert "Plan limit reached" in second_goal.json()["detail"]


def test_habit_and_daily_log_crud_happy_path(client: TestClient) -> None:
    register_payload = _register_user(client, email="crud-path@example.com")
    access_token = register_payload["tokens"]["access_token"]
    headers = _auth_headers(access_token)

    create_habit = client.post(
        "/api/v1/habits",
        json={
            "name": "Morning Run",
            "description": "20 minutes daily",
            "frequency": "daily",
            "target_per_week": 7,
        },
        headers=headers,
    )
    assert create_habit.status_code == 201
    habit_id = create_habit.json()["id"]

    list_habits = client.get("/api/v1/habits", headers=headers)
    assert list_habits.status_code == 200
    assert len(list_habits.json()) == 1

    update_habit = client.patch(
        f"/api/v1/habits/{habit_id}",
        json={"name": "Morning Walk", "is_active": True},
        headers=headers,
    )
    assert update_habit.status_code == 200
    assert update_habit.json()["name"] == "Morning Walk"

    create_log = client.post(
        "/api/v1/daily-logs",
        json={"habit_id": habit_id, "log_date": "2026-03-04", "status": "done", "note": "Completed"},
        headers=headers,
    )
    assert create_log.status_code == 201
    daily_log_id = create_log.json()["id"]

    update_log = client.patch(
        f"/api/v1/daily-logs/{daily_log_id}",
        json={"status": "partial", "note": "Did 10 minutes"},
        headers=headers,
    )
    assert update_log.status_code == 200
    assert update_log.json()["status"] == "partial"

    list_logs = client.get(f"/api/v1/daily-logs?habit_id={habit_id}", headers=headers)
    assert list_logs.status_code == 200
    assert len(list_logs.json()) == 1
