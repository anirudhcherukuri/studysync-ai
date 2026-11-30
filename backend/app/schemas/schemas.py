from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, EmailStr, Field


# --- Auth ---
class UserRegister(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=150)
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=128)
    college: Optional[str] = ""
    degree: Optional[str] = ""
    academic_year: Optional[str] = "Sophomore"


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    id: int
    email: EmailStr
    full_name: str
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


# --- Profile ---
class ProfileBase(BaseModel):
    full_name: Optional[str] = Field(None, min_length=2, max_length=150)
    college: str = Field(default="", max_length=200)
    degree: str = Field(default="", max_length=150)
    academic_year: str = Field(default="Sophomore", max_length=50)
    bio: str = Field(default="", max_length=2000)
    avatar_url: str = Field(default="", max_length=500)
    skills: List[str] = Field(default_factory=list)
    subjects: List[str] = Field(default_factory=list)
    learning_goals: List[str] = Field(default_factory=list)
    skill_level: str = Field(default="Intermediate", max_length=50)


class ProfileOut(ProfileBase):
    id: int
    user_id: int
    email: EmailStr
    full_name: str
    completion_percent: int
    updated_at: datetime

    model_config = {"from_attributes": True}


# --- Preferences ---
class PreferenceUpdate(BaseModel):
    subjects: List[str] = Field(default_factory=list)
    learning_goals: List[str] = Field(default_factory=list)
    skill_level: str = Field(default="Intermediate", max_length=50)
    available_days: List[str] = Field(default_factory=list)
    available_slots: List[str] = Field(default_factory=list)
    preferred_group_size: int = Field(default=4, ge=2, le=12)
    learning_mode: str = Field(default="group", pattern="^(group|individual|hybrid)$")
    collaboration_style: str = Field(default="discussion", max_length=80)


class PreferenceOut(PreferenceUpdate):
    id: int
    user_id: int
    updated_at: datetime

    model_config = {"from_attributes": True}


# --- Matching / Recommendations ---
class MatchBreakdown(BaseModel):
    subject_similarity: float
    goal_similarity: float
    availability_overlap: float
    skill_compatibility: float
    learning_preference: float


class RecommendedPartnerOut(BaseModel):
    user_id: int
    full_name: str
    email: str
    college: str
    degree: str
    academic_year: str
    bio: str
    avatar_url: str
    skill_level: str
    subjects: List[str]
    learning_goals: List[str]
    available_days: List[str]
    available_slots: List[str]
    preferred_group_size: int
    learning_mode: str
    collaboration_style: str
    compatibility_score: float
    breakdown: MatchBreakdown
    shared_subjects: List[str]
    shared_goals: List[str]
    overlapping_days: List[str]
    overlapping_slots: List[str]
    explanation: str
    connection_status: Optional[str] = None  # None, pending_sent, pending_received, accepted


# --- Study Groups ---
class StudyGroupCreate(BaseModel):
    name: str = Field(..., min_length=3, max_length=180)
    subject: str = Field(..., min_length=2, max_length=120)
    description: str = Field(default="", max_length=2000)
    learning_goal: str = Field(default="", max_length=255)
    skill_level: str = Field(default="Intermediate", max_length=50)
    max_members: int = Field(default=5, ge=2, le=20)
    progress_percent: float = Field(default=0.0, ge=0.0, le=100.0)


class StudyGroupUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=3, max_length=180)
    subject: Optional[str] = Field(None, min_length=2, max_length=120)
    description: Optional[str] = Field(None, max_length=2000)
    learning_goal: Optional[str] = Field(None, max_length=255)
    skill_level: Optional[str] = Field(None, max_length=50)
    max_members: Optional[int] = Field(None, ge=2, le=20)
    progress_percent: Optional[float] = Field(None, ge=0.0, le=100.0)


class GroupMemberOut(BaseModel):
    user_id: int
    full_name: str
    email: str
    college: str
    skill_level: str
    role: str
    joined_at: datetime


class StudyGroupOut(BaseModel):
    id: int
    name: str
    subject: str
    description: str
    learning_goal: str
    skill_level: str
    max_members: int
    progress_percent: float
    creator_id: int
    member_count: int
    is_member: bool
    members: List[GroupMemberOut] = []
    created_at: datetime


# --- Study Sessions ---
class StudySessionCreate(BaseModel):
    title: str = Field(..., min_length=2, max_length=180)
    subject: str = Field(..., min_length=2, max_length=120)
    description: str = Field(default="", max_length=1000)
    session_date: str = Field(..., pattern=r"^\d{4}-\d{2}-\d{2}$")
    start_time: str = Field(..., pattern=r"^\d{2}:\d{2}$")
    end_time: str = Field(..., pattern=r"^\d{2}:\d{2}$")
    duration_hours: float = Field(default=1.5, gt=0.0, le=12.0)
    group_id: Optional[int] = None
    status: str = Field(default="scheduled", pattern="^(scheduled|completed|cancelled)$")


class StudySessionUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=2, max_length=180)
    subject: Optional[str] = Field(None, min_length=2, max_length=120)
    description: Optional[str] = Field(None, max_length=1000)
    session_date: Optional[str] = Field(None, pattern=r"^\d{4}-\d{2}-\d{2}$")
    start_time: Optional[str] = Field(None, pattern=r"^\d{2}:\d{2}$")
    end_time: Optional[str] = Field(None, pattern=r"^\d{2}:\d{2}$")
    duration_hours: Optional[float] = Field(None, gt=0.0, le=12.0)
    group_id: Optional[int] = None
    status: Optional[str] = Field(None, pattern="^(scheduled|completed|cancelled)$")


class StudySessionOut(BaseModel):
    id: int
    user_id: int
    group_id: Optional[int]
    group_name: Optional[str] = None
    title: str
    subject: str
    description: str
    session_date: str
    start_time: str
    end_time: str
    duration_hours: float
    status: str
    created_at: datetime


# --- Progress ---
class ProgressCreate(BaseModel):
    subject: str = Field(..., min_length=2, max_length=120)
    hours_logged: float = Field(..., gt=0.0, le=24.0)
    sessions_completed: int = Field(default=1, ge=0, le=20)
    goals_completed: int = Field(default=0, ge=0, le=20)
    notes: str = Field(default="", max_length=1000)


class ProgressRecordOut(BaseModel):
    id: int
    user_id: int
    subject: str
    hours_logged: float
    sessions_completed: int
    goals_completed: int
    notes: str
    recorded_at: datetime

    model_config = {"from_attributes": True}


class SubjectProgressItem(BaseModel):
    subject: str
    hours: float
    sessions: int
    goals: int


class WeeklyActivityItem(BaseModel):
    day: str
    hours: float
    sessions: int


class ProgressSummaryOut(BaseModel):
    total_hours: float
    completed_sessions: int
    goals_completed: int
    subject_breakdown: List[SubjectProgressItem]
    weekly_activity: List[WeeklyActivityItem]
    recent_records: List[ProgressRecordOut]


# --- Collaboration Requests ---
class CollaborationRequestCreate(BaseModel):
    receiver_id: int
    message: str = Field(default="Hi! I would love to collaborate and study together.", max_length=500)


class CollaborationRequestAction(BaseModel):
    status: str = Field(..., pattern="^(accepted|rejected|blocked)$")


class CollaborationUserBrief(BaseModel):
    id: int
    full_name: str
    email: str
    college: str
    skill_level: str
    subjects: List[str]


class CollaborationRequestOut(BaseModel):
    id: int
    sender_id: int
    receiver_id: int
    message: str
    status: str
    compatibility_score: float
    created_at: datetime
    sender: CollaborationUserBrief
    receiver: CollaborationUserBrief


# --- Local AI Study Plan Generator ---
class StudyPlanRequest(BaseModel):
    subject: str = Field(..., min_length=2, max_length=120)
    learning_goal: str = Field(..., min_length=3, max_length=255)
    skill_level: str = Field(default="Intermediate", pattern="^(Beginner|Intermediate|Advanced)$")
    daily_hours: float = Field(default=2.0, ge=0.5, le=8.0)


class StudyPlanDay(BaseModel):
    day: int
    title: str
    topics: List[str]
    practice_activity: str
    group_activity: str
    milestone: str
    estimated_hours: float


class StudyPlanOut(BaseModel):
    provider: str
    subject: str
    learning_goal: str
    skill_level: str
    daily_hours: float
    overview: str
    milestones: List[str]
    days: List[StudyPlanDay]


# --- Notifications & Dashboard ---
class NotificationOut(BaseModel):
    id: int
    title: str
    message: str
    type: str
    is_read: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class DashboardOut(BaseModel):
    user_name: str
    profile_completion: int
    active_groups_count: int
    total_study_hours: float
    upcoming_sessions_count: int
    pending_requests_count: int
    accepted_connections_count: int
    upcoming_sessions: List[StudySessionOut]
    recommended_partners: List[RecommendedPartnerOut]
    weekly_analytics: List[WeeklyActivityItem]
    recent_activities: List[NotificationOut]
