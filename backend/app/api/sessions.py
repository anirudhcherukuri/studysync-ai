from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload
from app.api.deps import get_current_user
from app.database.session import get_db
from app.models.models import GroupMembership, Notification, ProgressRecord, StudyGroup, StudySession, User
from app.schemas.schemas import StudySessionCreate, StudySessionOut, StudySessionUpdate

router = APIRouter(prefix="/api/sessions", tags=["Study Schedule"])


def _serialize_session(s: StudySession) -> StudySessionOut:
    return StudySessionOut(
        id=s.id,
        user_id=s.user_id,
        group_id=s.group_id,
        group_name=s.group.name if s.group else None,
        title=s.title,
        subject=s.subject,
        description=s.description,
        session_date=s.session_date,
        start_time=s.start_time,
        end_time=s.end_time,
        duration_hours=s.duration_hours,
        status=s.status,
        created_at=s.created_at,
    )


@router.get("", response_model=List[StudySessionOut])
def list_sessions(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    user_group_ids = [
        m.group_id
        for m in db.query(GroupMembership).filter(GroupMembership.user_id == current_user.id).all()
    ]
    query = db.query(StudySession).options(joinedload(StudySession.group))
    if user_group_ids:
        sessions = query.filter(
            (StudySession.user_id == current_user.id) | (StudySession.group_id.in_(user_group_ids))
        ).order_by(StudySession.session_date.asc(), StudySession.start_time.asc()).all()
    else:
        sessions = query.filter(StudySession.user_id == current_user.id).order_by(
            StudySession.session_date.asc(), StudySession.start_time.asc()
        ).all()

    return [_serialize_session(s) for s in sessions]


@router.post("", response_model=StudySessionOut, status_code=status.HTTP_201_CREATED)
def create_session(
    payload: StudySessionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.group_id is not None:
        group = db.query(StudyGroup).filter(StudyGroup.id == payload.group_id).first()
        if not group:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Selected study group not found.")

    session = StudySession(
        user_id=current_user.id,
        group_id=payload.group_id,
        title=payload.title.strip(),
        subject=payload.subject.strip(),
        description=payload.description.strip(),
        session_date=payload.session_date,
        start_time=payload.start_time,
        end_time=payload.end_time,
        duration_hours=payload.duration_hours,
        status=payload.status,
    )
    db.add(session)
    db.add(
        Notification(
            user_id=current_user.id,
            title="Study Session Scheduled",
            message=f"'{session.title}' scheduled for {session.session_date} at {session.start_time}.",
            type="session",
        )
    )
    db.commit()
    db.refresh(session)
    session = db.query(StudySession).options(joinedload(StudySession.group)).filter(StudySession.id == session.id).first()
    return _serialize_session(session)


@router.put("/{session_id}", response_model=StudySessionOut)
def update_session(
    session_id: int,
    payload: StudySessionUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    session = (
        db.query(StudySession)
        .options(joinedload(StudySession.group))
        .filter(StudySession.id == session_id)
        .first()
    )
    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Study session not found.")
    if session.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You can only edit your own sessions.")

    prev_status = session.status
    if payload.title is not None:
        session.title = payload.title.strip()
    if payload.subject is not None:
        session.subject = payload.subject.strip()
    if payload.description is not None:
        session.description = payload.description.strip()
    if payload.session_date is not None:
        session.session_date = payload.session_date
    if payload.start_time is not None:
        session.start_time = payload.start_time
    if payload.end_time is not None:
        session.end_time = payload.end_time
    if payload.duration_hours is not None:
        session.duration_hours = payload.duration_hours
    if payload.group_id is not None:
        session.group_id = payload.group_id
    if payload.status is not None:
        session.status = payload.status

    # Automatically log a progress record if session transitions to completed
    if prev_status != "completed" and session.status == "completed":
        db.add(
            ProgressRecord(
                user_id=current_user.id,
                subject=session.subject,
                hours_logged=session.duration_hours,
                sessions_completed=1,
                goals_completed=0,
                notes=f"Completed session: {session.title}",
            )
        )

    db.commit()
    db.refresh(session)
    session = db.query(StudySession).options(joinedload(StudySession.group)).filter(StudySession.id == session.id).first()
    return _serialize_session(session)


@router.delete("/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_session(
    session_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    session = db.query(StudySession).filter(StudySession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Study session not found.")
    if session.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You can only delete your own sessions.")
    db.delete(session)
    db.commit()
    return None
