from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import or_
from sqlalchemy.orm import Session, joinedload
from app.algorithms.matching import calculate_match_for_pair
from app.api.deps import get_current_user
from app.database.session import get_db
from app.models.models import CollaborationRequest, Notification, User
from app.schemas.schemas import (
    CollaborationRequestAction,
    CollaborationRequestCreate,
    CollaborationRequestOut,
    CollaborationUserBrief,
)

router = APIRouter(prefix="/api/collaborations", tags=["Collaboration Requests"])


def _user_brief(u: User) -> CollaborationUserBrief:
    prof = u.profile
    pref = u.preference
    subjects = (pref.subjects if pref and pref.subjects else (prof.subjects if prof else [])) or []
    return CollaborationUserBrief(
        id=u.id,
        full_name=u.full_name,
        email=u.email,
        college=prof.college if prof else "",
        skill_level=(pref.skill_level if pref else None) or (prof.skill_level if prof else "Intermediate"),
        subjects=subjects,
    )


def _serialize_collab(req: CollaborationRequest) -> CollaborationRequestOut:
    return CollaborationRequestOut(
        id=req.id,
        sender_id=req.sender_id,
        receiver_id=req.receiver_id,
        message=req.message,
        status=req.status,
        compatibility_score=req.compatibility_score,
        created_at=req.created_at,
        sender=_user_brief(req.sender),
        receiver=_user_brief(req.receiver),
    )


@router.get("", response_model=List[CollaborationRequestOut])
def list_collaborations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    reqs = (
        db.query(CollaborationRequest)
        .options(
            joinedload(CollaborationRequest.sender).joinedload(User.profile),
            joinedload(CollaborationRequest.sender).joinedload(User.preference),
            joinedload(CollaborationRequest.receiver).joinedload(User.profile),
            joinedload(CollaborationRequest.receiver).joinedload(User.preference),
        )
        .filter(
            or_(
                CollaborationRequest.sender_id == current_user.id,
                CollaborationRequest.receiver_id == current_user.id,
            )
        )
        .order_by(CollaborationRequest.created_at.desc())
        .all()
    )
    return [_serialize_collab(r) for r in reqs]


@router.post("", response_model=CollaborationRequestOut, status_code=status.HTTP_201_CREATED)
def send_collaboration_request(
    payload: CollaborationRequestCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.receiver_id == current_user.id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot send a request to yourself.")

    receiver = (
        db.query(User)
        .options(joinedload(User.profile), joinedload(User.preference))
        .filter(User.id == payload.receiver_id, User.is_active.is_(True))
        .first()
    )
    if not receiver:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Target student not found.")

    existing = (
        db.query(CollaborationRequest)
        .filter(
            or_(
                (CollaborationRequest.sender_id == current_user.id)
                & (CollaborationRequest.receiver_id == receiver.id),
                (CollaborationRequest.sender_id == receiver.id)
                & (CollaborationRequest.receiver_id == current_user.id),
            )
        )
        .first()
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"A collaboration request already exists with status '{existing.status}'.",
        )

    score = 0.0
    if current_user.profile and current_user.preference and receiver.profile and receiver.preference:
        match_info = calculate_match_for_pair(
            current_user.profile,
            current_user.preference,
            receiver,
            receiver.profile,
            receiver.preference,
        )
        score = match_info["compatibility_score"]

    req = CollaborationRequest(
        sender_id=current_user.id,
        receiver_id=receiver.id,
        message=payload.message.strip(),
        status="pending",
        compatibility_score=score,
    )
    db.add(req)
    db.add(
        Notification(
            user_id=receiver.id,
            title="New Study Partner Request",
            message=f"{current_user.full_name} ({score}% match) sent you a collaboration request.",
            type="collaboration",
        )
    )
    db.commit()

    req = (
        db.query(CollaborationRequest)
        .options(
            joinedload(CollaborationRequest.sender).joinedload(User.profile),
            joinedload(CollaborationRequest.sender).joinedload(User.preference),
            joinedload(CollaborationRequest.receiver).joinedload(User.profile),
            joinedload(CollaborationRequest.receiver).joinedload(User.preference),
        )
        .filter(CollaborationRequest.id == req.id)
        .first()
    )
    return _serialize_collab(req)


@router.put("/{request_id}", response_model=CollaborationRequestOut)
def respond_collaboration_request(
    request_id: int,
    payload: CollaborationRequestAction,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    req = (
        db.query(CollaborationRequest)
        .options(
            joinedload(CollaborationRequest.sender).joinedload(User.profile),
            joinedload(CollaborationRequest.sender).joinedload(User.preference),
            joinedload(CollaborationRequest.receiver).joinedload(User.profile),
            joinedload(CollaborationRequest.receiver).joinedload(User.preference),
        )
        .filter(CollaborationRequest.id == request_id)
        .first()
    )
    if not req:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Collaboration request not found.")
    if req.receiver_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the recipient can accept, reject, or block this request.",
        )

    req.status = payload.status
    if payload.status == "accepted":
        db.add(
            Notification(
                user_id=req.sender_id,
                title="Collaboration Request Accepted",
                message=f"{current_user.full_name} accepted your study partner request!",
                type="collaboration",
            )
        )
    db.commit()
    db.refresh(req)
    return _serialize_collab(req)
