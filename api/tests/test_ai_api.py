import secrets

TEST_PASSWORD = secrets.token_urlsafe(20) + "9aA!"
from datetime import date

from fastapi.testclient import TestClient


def _register_and_auth(client: TestClient, *, email: str) -> dict[str, str]:
    response = client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": TEST_PASSWORD, "full_name": "AI Runner"},
    )
    assert response.status_code == 201, response.text
    token = response.json()["tokens"]["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_ai_checkin_run_creates_intervention(client: TestClient) -> None:
    headers = _register_and_auth(client, email="ai-checkin@example.com")

    create_habit = client.post(
        "/api/v1/habits",
        json={"name": "Daily Focus", "description": "15 min deep work", "frequency": "daily", "target_per_week": 7},
        headers=headers,
    )
    assert create_habit.status_code == 201
    habit_id = create_habit.json()["id"]

    create_log = client.post(
        "/api/v1/daily-logs",
        json={
            "habit_id": habit_id,
            "log_date": date.today().isoformat(),
            "status": "done",
            "note": "Finished one focused block",
        },
        headers=headers,
    )
    assert create_log.status_code == 201

    run_checkin = client.post("/api/v1/ai/check-in/run", headers=headers)
    assert run_checkin.status_code == 200, run_checkin.text
    intervention = run_checkin.json()
    assert intervention["id"] > 0
    assert intervention["type"] in {"checkin", "nudge", "escalation", "safety"}
    assert intervention["title"]
    assert intervention["message"]

    list_interventions = client.get("/api/v1/ai/interventions", headers=headers)
    assert list_interventions.status_code == 200
    items = list_interventions.json()
    assert len(items) >= 1
    assert items[0]["id"] == intervention["id"]

    behavior_profile = client.get("/api/v1/ai/behavior-profile", headers=headers)
    assert behavior_profile.status_code == 200
    assert behavior_profile.json()["user_id"] > 0
