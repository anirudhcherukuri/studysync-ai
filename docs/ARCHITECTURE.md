# StudySync AI Architecture

## Overview
StudySync AI is designed with a clean layered architecture:

1. **API Layer (`app/api/`):** FastAPI routers handling HTTP validation, JWT auth dependencies (`get_current_user`), and serialization.
2. **Algorithm & Service Layer (`app/algorithms/`, `app/services/`):**
   - `matching.py`: Multi-factor weighted compatibility calculator (30% Subject, 25% Goal, 20% Availability, 15% Skill, 10% Preference) with human-readable match explanations.
   - `study_plan_service.py`: Modular `StudyPlanProvider` interface with `LocalRuleBasedStudyPlanProvider` generating 7-day curricula, solo exercises, group activities, and milestones without external APIs.
3. **Persistence Layer (`app/models/`, `app/database/`):** SQLAlchemy ORM models backed by local SQLite (`studysync.db`).
4. **Frontend (`frontend/src/`):** React + TypeScript SPA with Vite proxy to `/api`, protected routes via `AuthProvider`, and Recharts analytics.
