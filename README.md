# Steadstep

A bilingual habit tracker with daily logs, streaks and rule-based check-ins in English and Arabic.

![Steadstep home page with language switcher and dashboard links](preview.png)

## How it works

~~~mermaid
flowchart LR
    Web[Next.js dashboard] --> API[FastAPI]
    Logs[Goal and habit logs] --> API
    API <--> DB[(SQLite)]
    API --> Signals[Streaks and completion rates]
    Signals --> Rules[Check-in rules]
    Rules --> Messages[Arabic and English templates]
    Messages --> API
~~~

The dashboard shows counts, settings and check-in history. Create habits and log progress through the API. The check-in engine runs locally without an external model or API key.

## Start locally

Use Python 3.11 and Node.js 22 with npm. Run the following in two PowerShell windows from the repository root.

**API**

~~~powershell
cd api
py -3.11 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
~~~

**Web**

~~~powershell
cd web
npm install
npm run dev
~~~

Open [the web app](http://127.0.0.1:3000) and register a test account. Use **AR** to switch to right-to-left navigation. Under **Check-ins**, choose **Run Check-in** to see the result. Set your preferred message language under **Settings**.

## Record a reading session

Run this Python example in the API environment while the server is running. It creates a fresh demo account, records a completed habit and prints the generated check-in.

~~~python
from datetime import date
from uuid import uuid4
import httpx

with httpx.Client(base_url="http://127.0.0.1:8000/api/v1/") as api:
    account = api.post("auth/register", json={
        "email": f"reader-{uuid4().hex}@example.com",
        "password": uuid4().hex
    }).raise_for_status().json()
    api.headers["Authorization"] = "Bearer " + account["tokens"]["access_token"]
    habit = api.post("habits", json={
        "name": "Read for 15 minutes", "frequency": "daily", "target_per_week": 7
    }).raise_for_status().json()
    api.post("daily-logs", json={
        "habit_id": habit["id"], "status": "done", "log_date": date.today().isoformat()
    }).raise_for_status()
    print(api.post("ai/check-in/run").raise_for_status().json()["message"])
~~~

## Tests and limitations

Run **python -m pytest -q** from api with the environment activated. Run **npm run build** from web to check the client. The [API explorer](http://127.0.0.1:8000/docs) lists the routes.

This is a local demo. Use fictional data. SQLite persists entries on disk, the browser stores session tokens locally, and the default signing key rotates when the API process restarts. Use a fresh environment without an existing DATABASE_URL because startup applies migrations. Keep both servers on loopback.

The activity scores and language rules are simple heuristics. They cannot assess wellbeing or provide emergency support. This edition excludes mobile clients, billing integrations, scheduled workers and hosted AI services.
