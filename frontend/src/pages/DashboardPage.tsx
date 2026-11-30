import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  ArrowRight,
  Bell,
  Calendar,
  Clock,
  Sparkles,
  UserCheck,
  Users,
} from 'lucide-react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { dashboardApi, extractErrorMessage } from '../services/api';
import type { DashboardData } from '../types';

export const DashboardPage: React.FC = () => {
  const [data, setData] = useState<DashboardData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    dashboardApi
      .get()
      .then(setData)
      .catch((err) => setError(extractErrorMessage(err, 'Failed to load dashboard')))
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="space-y-6 animate-pulse">
        <div className="h-20 bg-slate-200 rounded-2xl" />
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {[1, 2, 3, 4].map((i) => (
            <div key={i} className="h-28 bg-slate-200 rounded-2xl" />
          ))}
        </div>
      </div>
    );
  }

  if (error || !data) {
    return (
      <div className="p-6 rounded-2xl bg-rose-50 border border-rose-200 text-rose-700">
        {error || 'Unable to load dashboard data.'}
      </div>
    );
  }

  const statCards = [
    {
      label: 'Profile Completion',
      value: `${data.profile_completion}%`,
      sub: data.profile_completion < 100 ? 'Complete preferences for better matches' : 'All set for matching',
      icon: UserCheck,
      color: 'bg-indigo-50 text-indigo-600',
    },
    {
      label: 'Active Study Groups',
      value: data.active_groups_count,
      sub: `${data.accepted_connections_count} peer connections`,
      icon: Users,
      color: 'bg-sky-50 text-sky-600',
    },
    {
      label: 'Total Study Hours',
      value: `${data.total_study_hours}h`,
      sub: 'Logged across all subjects',
      icon: Clock,
      color: 'bg-emerald-50 text-emerald-600',
    },
    {
      label: 'Upcoming Sessions',
      value: data.upcoming_sessions_count,
      sub: `${data.pending_requests_count} pending partner requests`,
      icon: Calendar,
      color: 'bg-amber-50 text-amber-600',
    },
  ];

  return (
    <div className="space-y-6">
      {/* Header Banner */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 bg-white p-6 rounded-2xl border border-slate-200/80 shadow-sm">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">
            Welcome back, {data.user_name}
          </h1>
          <p className="text-sm text-slate-600 mt-1">
            Here is your live study overview, compatibility matches, and upcoming schedule.
          </p>
        </div>
        <div className="flex flex-wrap gap-2.5">
          <Link
            to="/matches"
            className="inline-flex items-center gap-1.5 px-4 py-2.5 rounded-xl bg-indigo-600 text-white text-sm font-semibold hover:bg-indigo-700 transition shadow-sm"
          >
            <Sparkles className="w-4 h-4" /> Find Study Partners
          </Link>
          <Link
            to="/study-plan"
            className="inline-flex items-center gap-1.5 px-4 py-2.5 rounded-xl bg-slate-100 text-slate-800 text-sm font-semibold hover:bg-slate-200 transition"
          >
            Generate AI Plan
          </Link>
        </div>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {statCards.map((card) => (
          <div
            key={card.label}
            className="bg-white p-5 rounded-2xl border border-slate-200/80 shadow-sm hover:shadow-md transition"
          >
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                {card.label}
              </span>
              <div className={`w-9 h-9 rounded-xl flex items-center justify-center ${card.color}`}>
                <card.icon className="w-4 h-4" />
              </div>
            </div>
            <p className="mt-3 text-2xl font-extrabold text-slate-900">{card.value}</p>
            <p className="mt-1 text-xs text-slate-500">{card.sub}</p>
          </div>
        ))}
      </div>

      {/* Analytics + Upcoming Sessions */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 bg-white p-6 rounded-2xl border border-slate-200/80 shadow-sm">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h2 className="text-base font-bold text-slate-900">Weekly Learning Analytics</h2>
              <p className="text-xs text-slate-500">Study hours logged over the past 7 days</p>
            </div>
            <Link to="/progress" className="text-xs font-semibold text-indigo-600 hover:text-indigo-700 flex items-center gap-1">
              Full Analytics <ArrowRight className="w-3.5 h-3.5" />
            </Link>
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.weekly_analytics}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" vertical={false} />
                <XAxis dataKey="day" tick={{ fontSize: 12, fill: '#64748b' }} axisLine={false} tickLine={false} />
                <YAxis tick={{ fontSize: 12, fill: '#64748b' }} axisLine={false} tickLine={false} />
                <Tooltip
                  contentStyle={{ borderRadius: '12px', border: '1px solid #e2e8f0', fontSize: '12px' }}
                />
                <Bar dataKey="hours" name="Hours" fill="#4f46e5" radius={[8, 8, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="bg-white p-6 rounded-2xl border border-slate-200/80 shadow-sm flex flex-col">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-base font-bold text-slate-900">Upcoming Sessions</h2>
            <Link to="/schedule" className="text-xs font-semibold text-indigo-600 hover:text-indigo-700">
              View All
            </Link>
          </div>
          {data.upcoming_sessions.length === 0 ? (
            <div className="flex-1 flex flex-col items-center justify-center text-center py-8">
              <Calendar className="w-8 h-8 text-slate-300 mb-2" />
              <p className="text-sm text-slate-500">No upcoming sessions scheduled.</p>
              <Link to="/schedule" className="mt-2 text-xs font-semibold text-indigo-600">
                + Schedule a session
              </Link>
            </div>
          ) : (
            <div className="space-y-3">
              {data.upcoming_sessions.map((s) => (
                <div key={s.id} className="p-3.5 rounded-xl bg-slate-50 border border-slate-200/70">
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-xs font-semibold px-2 py-0.5 rounded-md bg-indigo-50 text-indigo-700">
                      {s.subject}
                    </span>
                    <span className="text-xs text-slate-500">
                      {s.session_date} • {s.start_time}
                    </span>
                  </div>
                  <p className="mt-1.5 text-sm font-semibold text-slate-900 truncate">{s.title}</p>
                  {s.group_name && (
                    <p className="text-xs text-slate-500 mt-0.5 truncate">Group: {s.group_name}</p>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Recommended Partners + Recent Activities */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 bg-white p-6 rounded-2xl border border-slate-200/80 shadow-sm">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h2 className="text-base font-bold text-slate-900">Top Recommended Study Partners</h2>
              <p className="text-xs text-slate-500">Calculated dynamically from your subjects, goals & schedule</p>
            </div>
            <Link to="/matches" className="text-xs font-semibold text-indigo-600 hover:text-indigo-700 flex items-center gap-1">
              Explore All <ArrowRight className="w-3.5 h-3.5" />
            </Link>
          </div>
          {data.recommended_partners.length === 0 ? (
            <p className="text-sm text-slate-500 py-6">
              Complete your study preferences to see personalized recommendations.
            </p>
          ) : (
            <div className="grid sm:grid-cols-2 gap-4">
              {data.recommended_partners.map((p) => (
                <div
                  key={p.user_id}
                  className="p-4 rounded-xl border border-slate-200/80 bg-slate-50/50 hover:border-indigo-200 transition"
                >
                  <div className="flex items-start justify-between gap-2">
                    <div>
                      <h3 className="text-sm font-bold text-slate-900">{p.full_name}</h3>
                      <p className="text-xs text-slate-500">{p.college || 'University Student'}</p>
                    </div>
                    <span className="px-2.5 py-1 rounded-full text-xs font-bold bg-indigo-600 text-white">
                      {p.compatibility_score}% Match
                    </span>
                  </div>
                  <p className="mt-2.5 text-xs text-slate-600 line-clamp-2">{p.explanation}</p>
                  <div className="mt-3 flex flex-wrap gap-1.5">
                    {p.shared_subjects.slice(0, 3).map((subj) => (
                      <span
                        key={subj}
                        className="px-2 py-0.5 rounded-md bg-white border border-slate-200 text-[11px] font-medium text-slate-700"
                      >
                        {subj}
                      </span>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="bg-white p-6 rounded-2xl border border-slate-200/80 shadow-sm">
          <div className="flex items-center gap-2 mb-4">
            <Bell className="w-4 h-4 text-indigo-600" />
            <h2 className="text-base font-bold text-slate-900">Recent Activities</h2>
          </div>
          {data.recent_activities.length === 0 ? (
            <p className="text-sm text-slate-500 py-6">No recent activity yet.</p>
          ) : (
            <div className="space-y-3">
              {data.recent_activities.map((n) => (
                <div key={n.id} className="p-3 rounded-xl bg-slate-50 border border-slate-100">
                  <p className="text-xs font-semibold text-slate-900">{n.title}</p>
                  <p className="text-xs text-slate-600 mt-0.5">{n.message}</p>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
