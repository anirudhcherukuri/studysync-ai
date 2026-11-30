import axios from 'axios';
import type {
  CollaborationRequest,
  DashboardData,
  ProgressRecord,
  ProgressSummary,
  RecommendedPartner,
  StudentPreference,
  StudentProfile,
  StudyGroup,
  StudyPlan,
  StudySession,
  TokenResponse,
  User,
} from '../types';

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || '/api',
  headers: {
    'Content-Type': 'application/json',
  },
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('studysync_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (res) => res,
  (err) => {
    if (err.response?.status === 401 && !window.location.pathname.includes('/login')) {
      localStorage.removeItem('studysync_token');
      localStorage.removeItem('studysync_user');
    }
    return Promise.reject(err);
  }
);

export const extractErrorMessage = (error: unknown, fallback = 'Something went wrong'): string => {
  if (axios.isAxiosError(error)) {
    const detail = error.response?.data?.detail;
    if (typeof detail === 'string') return detail;
    if (Array.isArray(detail) && detail.length > 0) {
      return detail.map((d: { msg?: string }) => d.msg || '').filter(Boolean).join(', ');
    }
  }
  return fallback;
};

// Auth
export const authApi = {
  register: (payload: {
    full_name: string;
    email: string;
    password: string;
    college?: string;
    degree?: string;
    academic_year?: string;
  }) => api.post<TokenResponse>('/auth/register', payload).then((r) => r.data),

  login: (payload: { email: string; password: string }) =>
    api.post<TokenResponse>('/auth/login', payload).then((r) => r.data),

  me: () => api.get<User>('/auth/me').then((r) => r.data),
  logout: () => api.post('/auth/logout').then((r) => r.data),
};

// Dashboard
export const dashboardApi = {
  get: () => api.get<DashboardData>('/dashboard').then((r) => r.data),
  markNotificationRead: (id: number) =>
    api.post(`/dashboard/notifications/${id}/read`).then((r) => r.data),
};

// Profile & Preferences
export const profileApi = {
  getProfile: () => api.get<StudentProfile>('/profile').then((r) => r.data),
  updateProfile: (payload: Partial<StudentProfile>) =>
    api.put<StudentProfile>('/profile', payload).then((r) => r.data),
  getPreferences: () => api.get<StudentPreference>('/preferences').then((r) => r.data),
  updatePreferences: (payload: Partial<StudentPreference>) =>
    api.put<StudentPreference>('/preferences', payload).then((r) => r.data),
};

// Smart Matching
export const matchingApi = {
  getRecommendations: (params?: { subject?: string; skill_level?: string; min_score?: number }) =>
    api.get<RecommendedPartner[]>('/recommendations', { params }).then((r) => r.data),
};

// Study Groups
export const groupsApi = {
  list: (params?: { subject?: string; mine_only?: boolean }) =>
    api.get<StudyGroup[]>('/groups', { params }).then((r) => r.data),
  create: (payload: {
    name: string;
    subject: string;
    description: string;
    learning_goal: string;
    skill_level: string;
    max_members: number;
    progress_percent?: number;
  }) => api.post<StudyGroup>('/groups', payload).then((r) => r.data),
  update: (id: number, payload: Partial<StudyGroup>) =>
    api.put<StudyGroup>(`/groups/${id}`, payload).then((r) => r.data),
  join: (id: number) => api.post<StudyGroup>(`/groups/${id}/join`).then((r) => r.data),
  leave: (id: number) => api.post<StudyGroup>(`/groups/${id}/leave`).then((r) => r.data),
};

// Study Sessions
export const sessionsApi = {
  list: () => api.get<StudySession[]>('/sessions').then((r) => r.data),
  create: (payload: {
    title: string;
    subject: string;
    description: string;
    session_date: string;
    start_time: string;
    end_time: string;
    duration_hours: number;
    group_id?: number | null;
  }) => api.post<StudySession>('/sessions', payload).then((r) => r.data),
  update: (id: number, payload: Partial<StudySession>) =>
    api.put<StudySession>(`/sessions/${id}`, payload).then((r) => r.data),
  remove: (id: number) => api.delete(`/sessions/${id}`),
};

// Progress
export const progressApi = {
  getSummary: () => api.get<ProgressSummary>('/progress/summary').then((r) => r.data),
  logProgress: (payload: {
    subject: string;
    hours_logged: number;
    sessions_completed: number;
    goals_completed: number;
    notes: string;
  }) => api.post<ProgressRecord>('/progress', payload).then((r) => r.data),
};

// Collaborations
export const collaborationsApi = {
  list: () => api.get<CollaborationRequest[]>('/collaborations').then((r) => r.data),
  send: (receiver_id: number, message: string) =>
    api.post<CollaborationRequest>('/collaborations', { receiver_id, message }).then((r) => r.data),
  respond: (id: number, status: 'accepted' | 'rejected' | 'blocked') =>
    api.put<CollaborationRequest>(`/collaborations/${id}`, { status }).then((r) => r.data),
};

// AI Study Plan Generator
export const studyPlanApi = {
  generate: (payload: {
    subject: string;
    learning_goal: string;
    skill_level: 'Beginner' | 'Intermediate' | 'Advanced';
    daily_hours: number;
  }) => api.post<StudyPlan>('/study-plans/generate', payload).then((r) => r.data),
};

export default api;
