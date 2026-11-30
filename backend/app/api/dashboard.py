from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import or_
from sqlalchemy.orm import Session, joinedload
from app.algorithms.matching import generate_recommendations
from app.api.deps import get_current_user
from app.api.profile import compute_profile_completion
from app.api.progress import build_weekly_activity
from app.api.sessions import _serialize_session
from app.database.session import get_db
from app.models.models import (
    CollaborationRequest,
    GroupMembership,
    Notification,
    ProgressRecord,
    StudySession,
    User,
)
from app.schemas.schemas import DashboardOut, NotificationOut

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])


@router.get("", response_model=DashboardOut)
def get_dashboard(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    completion = 0
    if current_user.profile:
        completion = compute_profile_completion(current_user, current_user.profile, current_user.preference)

    memberships = db.query(GroupMembership).filter(GroupMembership.user_id == current_user.id).all()
    group_ids = [m.group_id for m in memberships]

    progress_records = (
        db.query(ProgressRecord)
        .filter(ProgressRecord.user_id == current_user.id)
        .order_by(ProgressRecord.recorded_at.desc())
        .all()
    )
    total_hours = round(sum(r.hours_logged for r in progress_records), 1)
    weekly_analytics = build_weekly_activity(progress_records)

    session_query = db.query(StudySession).options(joinedload(StudySession.group)).filter(
        StudySession.status == "scheduled"
    )
    if group_ids:
        upcoming_sessions = (
            session_query.filter(
                (StudySession.user_id == current_user.id) | (StudySession.group_id.in_(group_ids))
            )
            .order_by(StudySession.session_date.asc(), StudySession.start_time.asc())
            .all()
        )
    else:
        upcoming_sessions = (
            session_query.filter(StudySession.user_id == current_user.id)
            .order_by(StudySession.session_date.asc(), StudySession.start_time.asc())
            .all()
        )

    collab_requests = (
        db.query(CollaborationRequest)
        .filter(
            or_(
                CollaborationRequest.sender_id == current_user.id,
                CollaborationRequest.receiver_id == current_user.id,
            )
        )
        .all()
    )
    pending_count = sum(
        1 for r in collab_requests if r.receiver_id == current_user.id and r.status == "pending"
    )
    accepted_count = sum(1 for r in collab_requests if r.status == "accepted")

    candidates = (
        db.query(User)
        .options(joinedload(User.profile), joinedload(User.preference))
        .filter(User.id != current_user.id, User.is_active.is_(True))
        .all()
    )
    top_matches = generate_recommendations(current_user, candidates, collab_requests, limit=4)

    notifications = (
        db.query(Notification)
        .filter(Notification.user_id == current_user.id)
        .order_by(Notification.created_at.desc())
        .limit(8)
        .all()
    )

    return DashboardOut(
        user_name=current_user.full_name,
        profile_completion=completion,
        active_groups_count=len(group_ids),
        total_study_hours=total_hours,
        upcoming_sessions_count=len(upcoming_sessions),
        pending_requests_count=pending_count,
        accepted_connections_count=accepted_count,
        upcoming_sessions=[_serialize_session(s) for s in upcoming_sessions[:5]],
        recommended_partners=top_matches,
        weekly_analytics=weekly_analytics,
        recent_activities=[NotificationOut.model_validate(n) for n in notifications],
    )


@router.post("/notifications/{notification_id}/read")
def mark_notification_read(
    notification_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    notif = (
        db.query(Notification)
        .filter(Notification.id == notification_id, Notification.user_id == current_user.id)
        .first()
    )
    if not notif:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Notification not found.")
    notif.is_read = True
    db.commit()
    return {"status": "ok"}
