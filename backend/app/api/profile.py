from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.api.deps import get_current_user
from app.database.session import get_db
from app.models.models import StudentPreference, StudentProfile, User
from app.schemas.schemas import PreferenceOut, PreferenceUpdate, ProfileBase, ProfileOut

router = APIRouter(prefix="/api", tags=["Profile & Preferences"])


def compute_profile_completion(user: User, profile: StudentProfile, pref: StudentPreference | None) -> int:
    checks = [
        bool(user.full_name.strip()),
        bool(profile.college.strip()),
        bool(profile.degree.strip()),
        bool(profile.academic_year.strip()),
        bool(profile.bio.strip()),
        bool(profile.skills),
        bool(profile.subjects or (pref and pref.subjects)),
        bool(profile.learning_goals or (pref and pref.learning_goals)),
        bool(pref and pref.available_days),
        bool(pref and pref.available_slots),
    ]
    return int(round((sum(checks) / len(checks)) * 100))


def _serialize_profile(user: User, profile: StudentProfile, pref: StudentPreference | None) -> ProfileOut:
    return ProfileOut(
        id=profile.id,
        user_id=user.id,
        email=user.email,
        full_name=user.full_name,
        college=profile.college,
        degree=profile.degree,
        academic_year=profile.academic_year,
        bio=profile.bio,
        avatar_url=profile.avatar_url,
        skills=profile.skills or [],
        subjects=profile.subjects or [],
        learning_goals=profile.learning_goals or [],
        skill_level=profile.skill_level,
        completion_percent=compute_profile_completion(user, profile, pref),
        updated_at=profile.updated_at,
    )


@router.get("/profile", response_model=ProfileOut)
def get_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = current_user.profile
    if not profile:
        profile = StudentProfile(user_id=current_user.id)
        db.add(profile)
        db.commit()
        db.refresh(profile)
    return _serialize_profile(current_user, profile, current_user.preference)


@router.put("/profile", response_model=ProfileOut)
def update_profile(
    payload: ProfileBase,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = current_user.profile
    if not profile:
        profile = StudentProfile(user_id=current_user.id)
        db.add(profile)

    if payload.full_name:
        current_user.full_name = payload.full_name.strip()
    profile.college = payload.college.strip()
    profile.degree = payload.degree.strip()
    profile.academic_year = payload.academic_year.strip()
    profile.bio = payload.bio.strip()
    profile.avatar_url = payload.avatar_url.strip()
    profile.skills = [s.strip() for s in payload.skills if s.strip()]
    profile.subjects = [s.strip() for s in payload.subjects if s.strip()]
    profile.learning_goals = [g.strip() for g in payload.learning_goals if g.strip()]
    profile.skill_level = payload.skill_level.strip()

    db.commit()
    db.refresh(current_user)
    db.refresh(profile)
    return _serialize_profile(current_user, profile, current_user.preference)


@router.get("/preferences", response_model=PreferenceOut)
def get_preferences(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    pref = current_user.preference
    if not pref:
        pref = StudentPreference(user_id=current_user.id)
        db.add(pref)
        db.commit()
        db.refresh(pref)
    return PreferenceOut.model_validate(pref)


@router.put("/preferences", response_model=PreferenceOut)
def update_preferences(
    payload: PreferenceUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    pref = current_user.preference
    if not pref:
        pref = StudentPreference(user_id=current_user.id)
        db.add(pref)

    pref.subjects = [s.strip() for s in payload.subjects if s.strip()]
    pref.learning_goals = [g.strip() for g in payload.learning_goals if g.strip()]
    pref.skill_level = payload.skill_level.strip()
    pref.available_days = [d.strip() for d in payload.available_days if d.strip()]
    pref.available_slots = [s.strip() for s in payload.available_slots if s.strip()]
    pref.preferred_group_size = payload.preferred_group_size
    pref.learning_mode = payload.learning_mode
    pref.collaboration_style = payload.collaboration_style.strip()

    db.commit()
    db.refresh(pref)
    return PreferenceOut.model_validate(pref)
