from collections import defaultdict
from datetime import datetime, timedelta, timezone
from typing import Dict, List
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.api.deps import get_current_user
from app.database.session import get_db
from app.models.models import Notification, ProgressRecord, User
from app.schemas.schemas import (
    ProgressCreate,
    ProgressRecordOut,
    ProgressSummaryOut,
    SubjectProgressItem,
    WeeklyActivityItem,
)

router = APIRouter(prefix="/api/progress", tags=["Progress Tracker"])


def build_weekly_activity(records: List[ProgressRecord]) -> List[WeeklyActivityItem]:
    now = datetime.now(timezone.utc)
    day_buckets: Dict[str, Dict[str, float]] = {}
    ordered_labels: List[str] = []

    for i in range(6, -1, -1):
        d = (now - timedelta(days=i)).date()
        label = d.strftime("%a")
        key = d.isoformat()
        ordered_labels.append((key, label))
        day_buckets[key] = {"hours": 0.0, "sessions": 0}

    for r in records:
        rec_date = r.recorded_at.date().isoformat() if r.recorded_at else now.date().isoformat()
        if rec_date in day_buckets:
            day_buckets[rec_date]["hours"] += float(r.hours_logged)
            day_buckets[rec_date]["sessions"] += int(r.sessions_completed)

    return [
        WeeklyActivityItem(
            day=label,
            hours=round(day_buckets[key]["hours"], 1),
            sessions=int(day_buckets[key]["sessions"]),
        )
        for key, label in ordered_labels
    ]


@router.get("/summary", response_model=ProgressSummaryOut)
def get_progress_summary(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    records = (
        db.query(ProgressRecord)
        .filter(ProgressRecord.user_id == current_user.id)
        .order_by(ProgressRecord.recorded_at.desc())
        .all()
    )

    total_hours = round(sum(r.hours_logged for r in records), 1)
    completed_sessions = sum(r.sessions_completed for r in records)
    goals_completed = sum(r.goals_completed for r in records)

    subj_map: Dict[str, Dict[str, float]] = defaultdict(lambda: {"hours": 0.0, "sessions": 0, "goals": 0})
    for r in records:
        subj_map[r.subject]["hours"] += float(r.hours_logged)
        subj_map[r.subject]["sessions"] += int(r.sessions_completed)
        subj_map[r.subject]["goals"] += int(r.goals_completed)

    subject_breakdown = [
        SubjectProgressItem(
            subject=subj,
            hours=round(vals["hours"], 1),
            sessions=int(vals["sessions"]),
            goals=int(vals["goals"]),
        )
        for subj, vals in sorted(subj_map.items(), key=lambda x: x[1]["hours"], reverse=True)
    ]

    return ProgressSummaryOut(
        total_hours=total_hours,
        completed_sessions=completed_sessions,
        goals_completed=goals_completed,
        subject_breakdown=subject_breakdown,
        weekly_activity=build_weekly_activity(records),
        recent_records=[ProgressRecordOut.model_validate(r) for r in records[:15]],
    )


@router.post("", response_model=ProgressRecordOut, status_code=status.HTTP_201_CREATED)
def log_progress(
    payload: ProgressCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    record = ProgressRecord(
        user_id=current_user.id,
        subject=payload.subject.strip(),
        hours_logged=payload.hours_logged,
        sessions_completed=payload.sessions_completed,
        goals_completed=payload.goals_completed,
        notes=payload.notes.strip(),
    )
    db.add(record)
    db.add(
        Notification(
            user_id=current_user.id,
            title="Study Progress Logged",
            message=f"Logged {payload.hours_logged}h for {record.subject}.",
            type="progress",
        )
    )
    db.commit()
    db.refresh(record)
    return ProgressRecordOut.model_validate(record)
