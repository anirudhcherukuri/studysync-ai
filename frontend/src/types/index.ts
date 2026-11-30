export interface User {
  id: number;
  email: string;
  full_name: string;
  is_active: boolean;
  created_at: string;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface StudentProfile {
  id: number;
  user_id: number;
  email: string;
  full_name: string;
  college: string;
  degree: string;
  academic_year: string;
  bio: string;
  avatar_url: string;
  skills: string[];
  subjects: string[];
  learning_goals: string[];
  skill_level: string;
  completion_percent: number;
  updated_at: string;
}

export interface StudentPreference {
  id: number;
  user_id: number;
  subjects: string[];
  learning_goals: string[];
  skill_level: string;
  available_days: string[];
  available_slots: string[];
  preferred_group_size: number;
  learning_mode: 'group' | 'individual' | 'hybrid';
  collaboration_style: string;
  updated_at: string;
}

export interface MatchBreakdown {
  subject_similarity: number;
  goal_similarity: number;
  availability_overlap: number;
  skill_compatibility: number;
  learning_preference: number;
}

export interface RecommendedPartner {
  user_id: number;
  full_name: string;
  email: string;
  college: string;
  degree: string;
  academic_year: string;
  bio: string;
  avatar_url: string;
  skill_level: string;
  subjects: string[];
  learning_goals: string[];
  available_days: string[];
  available_slots: string[];
  preferred_group_size: number;
  learning_mode: string;
  collaboration_style: string;
  compatibility_score: number;
  breakdown: MatchBreakdown;
  shared_subjects: string[];
  shared_goals: string[];
  overlapping_days: string[];
  overlapping_slots: string[];
  explanation: string;
  connection_status: 'pending_sent' | 'pending_received' | 'accepted' | null;
}

export interface GroupMember {
  user_id: number;
  full_name: string;
  email: string;
  college: string;
  skill_level: string;
  role: string;
  joined_at: string;
}

export interface StudyGroup {
  id: number;
  name: string;
  subject: string;
  description: string;
  learning_goal: string;
  skill_level: string;
  max_members: number;
  progress_percent: number;
  creator_id: number;
  member_count: number;
  is_member: boolean;
  members: GroupMember[];
  created_at: string;
}

export interface StudySession {
  id: number;
  user_id: number;
  group_id: number | null;
  group_name: string | null;
  title: string;
  subject: string;
  description: string;
  session_date: string;
  start_time: string;
  end_time: string;
  duration_hours: number;
  status: 'scheduled' | 'completed' | 'cancelled';
  created_at: string;
}

export interface ProgressRecord {
  id: number;
  user_id: number;
  subject: string;
  hours_logged: number;
  sessions_completed: number;
  goals_completed: number;
  notes: string;
  recorded_at: string;
}

export interface SubjectProgress {
  subject: string;
  hours: number;
  sessions: number;
  goals: number;
}

export interface WeeklyActivity {
  day: string;
  hours: number;
  sessions: number;
}

export interface ProgressSummary {
  total_hours: number;
  completed_sessions: number;
  goals_completed: number;
  subject_breakdown: SubjectProgress[];
  weekly_activity: WeeklyActivity[];
  recent_records: ProgressRecord[];
}

export interface CollaborationUserBrief {
  id: number;
  full_name: string;
  email: string;
  college: string;
  skill_level: string;
  subjects: string[];
}

export interface CollaborationRequest {
  id: number;
  sender_id: number;
  receiver_id: number;
  message: string;
  status: 'pending' | 'accepted' | 'rejected' | 'blocked';
  compatibility_score: number;
  created_at: string;
  sender: CollaborationUserBrief;
  receiver: CollaborationUserBrief;
}

export interface StudyPlanDay {
  day: number;
  title: string;
  topics: string[];
  practice_activity: string;
  group_activity: string;
  milestone: string;
  estimated_hours: number;
}

export interface StudyPlan {
  provider: string;
  subject: string;
  learning_goal: string;
  skill_level: string;
  daily_hours: number;
  overview: string;
  milestones: string[];
  days: StudyPlanDay[];
}

export interface NotificationItem {
  id: number;
  title: string;
  message: string;
  type: string;
  is_read: boolean;
  created_at: string;
}

export interface DashboardData {
  user_name: string;
  profile_completion: number;
  active_groups_count: number;
  total_study_hours: number;
  upcoming_sessions_count: number;
  pending_requests_count: number;
  accepted_connections_count: number;
  upcoming_sessions: StudySession[];
  recommended_partners: RecommendedPartner[];
  weekly_analytics: WeeklyActivity[];
  recent_activities: NotificationItem[];
}
