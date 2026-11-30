from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import (
    auth,
    collaborations,
    dashboard,
    groups,
    matching,
    profile,
    progress,
    sessions,
    study_plans,
)
from app.core.config import settings
from app.database.session import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title=settings.APP_NAME,
    description="AI-Powered Collaborative Study Group Matcher (100% Local Edition)",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(profile.router)
app.include_router(matching.router)
app.include_router(groups.router)
app.include_router(sessions.router)
app.include_router(progress.router)
app.include_router(collaborations.router)
app.include_router(study_plans.router)
app.include_router(dashboard.router)


@app.get("/api/health", tags=["Health"])
def health_check():
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "mode": "local",
        "database": "sqlite",
    }
