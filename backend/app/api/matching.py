from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy import or_
from sqlalchemy.orm import Session, joinedload
from app.algorithms.matching import generate_recommendations
from app.api.deps import get_current_user
from app.database.session import get_db
from app.models.models import CollaborationRequest, User
from app.schemas.schemas import RecommendedPartnerOut

router = APIRouter(prefix="/api/recommendations", tags=["Smart Matching"])


@router.get("", response_model=List[RecommendedPartnerOut])
def get_recommendations(
    subject: Optional[str] = Query(None, description="Filter recommendations by subject"),
    skill_level: Optional[str] = Query(None, description="Filter by skill level"),
    min_score: float = Query(0.0, ge=0.0, le=100.0),
    limit: int = Query(25, ge=1, le=50),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    candidates = (
        db.query(User)
        .options(joinedload(User.profile), joinedload(User.preference))
        .filter(User.id != current_user.id, User.is_active.is_(True))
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

    ranked = generate_recommendations(
        current_user=current_user,
        candidates=candidates,
        collab_requests=collab_requests,
        limit=100,
    )

    if subject:
        subj_lower = subject.strip().lower()
        ranked = [
            r for r in ranked
            if any(subj_lower in s.lower() for s in r["subjects"])
        ]
    if skill_level:
        level_lower = skill_level.strip().lower()
        ranked = [r for r in ranked if r["skill_level"].lower() == level_lower]
    if min_score > 0:
        ranked = [r for r in ranked if r["compatibility_score"] >= min_score]

    return ranked[:limit]
