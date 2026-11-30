from datetime import datetime, timezone
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship
from app.database.session import Base


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(150), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False)

    profile = relationship("StudentProfile", back_populates="user", uselist=False, cascade="all, delete-orphan")
    preference = relationship("StudentPreference", back_populates="user", uselist=False, cascade="all, delete-orphan")
    memberships = relationship("GroupMembership", back_populates="user", cascade="all, delete-orphan")
    created_groups = relationship("StudyGroup", back_populates="creator", cascade="all, delete-orphan")
    study_sessions = relationship("StudySession", back_populates="user", cascade="all, delete-orphan")
    progress_records = relationship("ProgressRecord", back_populates="user", cascade="all, delete-orphan")
    sent_requests = relationship(
        "CollaborationRequest",
        foreign_keys="CollaborationRequest.sender_id",
        back_populates="sender",
        cascade="all, delete-orphan",
    )
    received_requests = relationship(
        "CollaborationRequest",
        foreign_keys="CollaborationRequest.receiver_id",
        back_populates="receiver",
        cascade="all, delete-orphan",
    )
    notifications = relationship("Notification", back_populates="user", cascade="all, delete-orphan")


class StudentProfile(Base):
    __tablename__ = "student_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    college = Column(String(200), default="", nullable=False)
    degree = Column(String(150), default="", nullable=False)
    academic_year = Column(String(50), default="Sophomore", nullable=False)
    bio = Column(Text, default="", nullable=False)
    avatar_url = Column(String(500), default="", nullable=False)
    skills = Column(JSON, default=list, nullable=False)
    subjects = Column(JSON, default=list, nullable=False)
    learning_goals = Column(JSON, default=list, nullable=False)
    skill_level = Column(String(50), default="Intermediate", nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False)

    user = relationship("User", back_populates="profile")


class StudentPreference(Base):
    __tablename__ = "student_preferences"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    subjects = Column(JSON, default=list, nullable=False)
    learning_goals = Column(JSON, default=list, nullable=False)
    skill_level = Column(String(50), default="Intermediate", nullable=False)
    available_days = Column(JSON, default=list, nullable=False)
    available_slots = Column(JSON, default=list, nullable=False)
    preferred_group_size = Column(Integer, default=4, nullable=False)
    learning_mode = Column(String(50), default="group", nullable=False)  # group, individual, hybrid
    collaboration_style = Column(String(80), default="discussion", nullable=False)  # discussion, project_based, structured, peer_review
    updated_at = Column(DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False)

    user = relationship("User", back_populates="preference")


class StudyGroup(Base):
    __tablename__ = "study_groups"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(180), nullable=False)
    subject = Column(String(120), nullable=False, index=True)
    description = Column(Text, default="", nullable=False)
    learning_goal = Column(String(255), default="", nullable=False)
    skill_level = Column(String(50), default="Intermediate", nullable=False)
    max_members = Column(Integer, default=5, nullable=False)
    progress_percent = Column(Float, default=0.0, nullable=False)
    creator_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False)

    creator = relationship("User", back_populates="created_groups")
    memberships = relationship("GroupMembership", back_populates="group", cascade="all, delete-orphan")
    sessions = relationship("StudySession", back_populates="group")


class GroupMembership(Base):
    __tablename__ = "group_memberships"
    __table_args__ = (UniqueConstraint("group_id", "user_id", name="uq_group_user"),)

    id = Column(Integer, primary_key=True, index=True)
    group_id = Column(Integer, ForeignKey("study_groups.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    role = Column(String(50), default="member", nullable=False)  # owner, member
    joined_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    group = relationship("StudyGroup", back_populates="memberships")
    user = relationship("User", back_populates="memberships")


class StudySession(Base):
    __tablename__ = "study_sessions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    group_id = Column(Integer, ForeignKey("study_groups.id", ondelete="SET NULL"), nullable=True)
    title = Column(String(180), nullable=False)
    subject = Column(String(120), nullable=False)
    description = Column(Text, default="", nullable=False)
    session_date = Column(String(20), nullable=False)  # YYYY-MM-DD
    start_time = Column(String(10), nullable=False)    # HH:MM
    end_time = Column(String(10), nullable=False)      # HH:MM
    duration_hours = Column(Float, default=1.5, nullable=False)
    status = Column(String(40), default="scheduled", nullable=False)  # scheduled, completed, cancelled
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False)

    user = relationship("User", back_populates="study_sessions")
    group = relationship("StudyGroup", back_populates="sessions")


class ProgressRecord(Base):
    __tablename__ = "progress_records"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    subject = Column(String(120), nullable=False)
    hours_logged = Column(Float, default=1.0, nullable=False)
    sessions_completed = Column(Integer, default=1, nullable=False)
    goals_completed = Column(Integer, default=0, nullable=False)
    notes = Column(Text, default="", nullable=False)
    recorded_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    user = relationship("User", back_populates="progress_records")


class CollaborationRequest(Base):
    __tablename__ = "collaboration_requests"
    __table_args__ = (UniqueConstraint("sender_id", "receiver_id", name="uq_collab_pair"),)

    id = Column(Integer, primary_key=True, index=True)
    sender_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    receiver_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    message = Column(Text, default="", nullable=False)
    status = Column(String(40), default="pending", nullable=False)  # pending, accepted, rejected, blocked
    compatibility_score = Column(Float, default=0.0, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False)

    sender = relationship("User", foreign_keys=[sender_id], back_populates="sent_requests")
    receiver = relationship("User", foreign_keys=[receiver_id], back_populates="received_requests")


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(180), nullable=False)
    message = Column(Text, nullable=False)
    type = Column(String(50), default="info", nullable=False)
    is_read = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    user = relationship("User", back_populates="notifications")
