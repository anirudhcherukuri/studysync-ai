from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.api.deps import get_current_user
from app.core.security import create_access_token, hash_password, verify_password
from app.database.session import get_db
from app.models.models import Notification, StudentPreference, StudentProfile, User
from app.schemas.schemas import TokenOut, UserLogin, UserOut, UserRegister

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post("/register", response_model=TokenOut, status_code=status.HTTP_201_CREATED)
def register(payload: UserRegister, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == payload.email.lower()).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="An account with this email already exists.",
        )

    user = User(
        email=payload.email.lower(),
        hashed_password=hash_password(payload.password),
        full_name=payload.full_name.strip(),
        is_active=True,
    )
    db.add(user)
    db.flush()

    profile = StudentProfile(
        user_id=user.id,
        college=(payload.college or "").strip(),
        degree=(payload.degree or "").strip(),
        academic_year=payload.academic_year or "Sophomore",
        bio="",
        avatar_url="",
        skills=[],
        subjects=[],
        learning_goals=[],
        skill_level="Intermediate",
    )
    preference = StudentPreference(
        user_id=user.id,
        subjects=[],
        learning_goals=[],
        skill_level="Intermediate",
        available_days=["Monday", "Wednesday", "Friday"],
        available_slots=["Evening"],
        preferred_group_size=4,
        learning_mode="group",
        collaboration_style="discussion",
    )
    welcome_notif = Notification(
        user_id=user.id,
        title="Welcome to StudySync AI!",
        message="Complete your profile and study preferences to unlock personalized partner matches.",
        type="welcome",
    )
    db.add_all([profile, preference, welcome_notif])
    db.commit()
    db.refresh(user)

    token = create_access_token({"sub": str(user.id), "email": user.email})
    return TokenOut(access_token=token, user=UserOut.model_validate(user))


@router.post("/login", response_model=TokenOut)
def login(payload: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email.lower()).first()
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive.",
        )

    token = create_access_token({"sub": str(user.id), "email": user.email})
    return TokenOut(access_token=token, user=UserOut.model_validate(user))


@router.get("/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user)):
    return UserOut.model_validate(current_user)


@router.post("/logout")
def logout(current_user: User = Depends(get_current_user)):
    return {"message": "Logged out successfully."}
