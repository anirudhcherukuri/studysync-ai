# StudySync AI — AI-Powered Collaborative Study Group Matcher

StudySync AI is a full-stack SaaS web application that pairs college students into compatible study groups using a dynamic multi-factor recommendation engine, local AI-style 7-day study plan generator, study group management, weekly scheduling, and progress analytics.

**100% Local Execution:** Runs completely on your Windows PC using FastAPI, SQLite, and React/Vite—no AWS services, no cloud dependencies, and no external AI API keys required.

---

## Tech Stack

- **Frontend:** React 18, TypeScript, Vite, Tailwind CSS, Lucide React, Recharts, React Router, Axios
- **Backend:** Python 3.11+, FastAPI, SQLAlchemy ORM, Pydantic, JWT (`python-jose`), `bcrypt`
- **Database:** Local persistent SQLite (`database/studysync.db`)
- **Testing:** Pytest + FastAPI `TestClient`

---

## Project Structure

```
studysync-ai/
├── frontend/
│   └── src/
│       ├── components/
│       ├── pages/
│       ├── layouts/
│       ├── hooks/
│       ├── services/
│       ├── types/
│       └── utils/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── core/
│   │   ├── database/
│   │   └── algorithms/
│   ├── tests/
│   └── requirements.txt
├── database/
├── docs/
├── .env.example
├── .gitignore
└── README.md
```

---

## Windows PowerShell Setup & Run Instructions

### 1. Backend Installation & Virtual Environment

Open **PowerShell** in `d:\AWS_project\studysync-ai\backend`:

```powershell
cd d:\AWS_project\studysync-ai\backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

> **Note:** If `python` points to a Windows Store stub, use your installed Python path directly (e.g., `C:\Users\<YourUser>\AppData\Local\Programs\Python\Python311\python.exe -m venv .venv`).

### 2. Initialize Database & Seed 25 Demo Students

From `d:\AWS_project\studysync-ai\backend` (with `.venv` activated):

```powershell
python -m app.database.seed
```

This creates `d:\AWS_project\studysync-ai\database\studysync.db` and seeds **25 realistic student accounts**, **5 study groups**, **study sessions**, **progress records**, **collaboration requests**, and **notifications**.

**Demo Login Credentials:**
- **Email:** `alex.morgan@studysync.edu`
- **Password:** `StudySync123!`

*(All 25 demo accounts use the password `StudySync123!`.)*

### 3. Run the Backend Server

```powershell
cd d:\AWS_project\studysync-ai\backend
.\.venv\Scripts\uvicorn.exe app.main:app --reload --host 127.0.0.1 --port 8000
```

- Backend API: `http://127.0.0.1:8000`
- Interactive Swagger Docs: `http://127.0.0.1:8000/docs`

### 4. Frontend Installation & Run

Open a **second PowerShell** window:

```powershell
cd d:\AWS_project\studysync-ai\frontend
npm install
npm run dev
```

- Frontend App URL: `http://localhost:5173`

### 5. Run Automated Backend Tests

```powershell
cd d:\AWS_project\studysync-ai\backend
.\.venv\Scripts\python.exe -m pytest -v
```

---

## Smart Matching Engine Weights

Recommendations are calculated dynamically for every candidate (excluding the logged-in user and any rejected/blocked peers):

- **Subject Similarity:** 30%
- **Learning Goal Similarity:** 25%
- **Availability Overlap:** 20%
- **Skill Compatibility:** 15%
- **Learning Preference (Mode, Style, Group Size):** 10%

---

## Troubleshooting (Windows)

1. **`Activate.ps1` execution policy error:**
   Run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` in PowerShell, then re-run `.\.venv\Scripts\Activate.ps1`.
2. **Port 8000 or 5173 already in use:**
   Change the backend port (`--port 8001`) and update the proxy target in `frontend/vite.config.ts`.
3. **Resetting the local database:**
   Delete `studysync-ai/database/studysync.db` and re-run `python -m app.database.seed`.
