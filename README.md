# <img src="assets/readme/icon.svg" width="36" alt="Steadstep icon"> Steadstep

Track goals and habits in English or Arabic. Daily logs feed streaks, completion rates and short rule-based check-ins.

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="assets/readme/hero.svg">
  <img src="assets/readme/hero.gif" width="100%" alt="A reading habit becomes a completed daily log and a check-in.">
</picture>

**Try a reading habit.** Record 15 minutes, run a check-in and compare the new result with your history. The web app shows counts and settings. Use the API to create habits and log progress. No external model or API key is needed.

![Steadstep home page with language switcher and dashboard links](preview.png)

[Start locally](#start-locally) · [Log a session](#record-a-reading-session) · [How it works](#how-it-works)

> Use fictional data and keep both servers on loopback. Start with a fresh environment without an existing `DATABASE_URL` because the API applies database migrations at startup.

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

## Data and limitations

SQLite keeps entries on disk. The browser stores session tokens locally. Restarting the API rotates the default signing key, so you may need to sign in again.

The activity scores and language rules are simple heuristics. They cannot assess wellbeing or provide emergency support. This edition excludes mobile clients, billing integrations, scheduled workers and hosted AI services.

### Development checks

Run **python -m pytest -q** from api with the environment activated. Run **npm run build** from web to check the client. The [API explorer](http://127.0.0.1:8000/docs) lists the routes.

[Static banner](assets/readme/hero.svg)
