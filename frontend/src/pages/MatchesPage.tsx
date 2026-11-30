import React, { useEffect, useState } from 'react';
import { Check, Clock, Filter, Send, Sparkles, UserPlus } from 'lucide-react';
import { collaborationsApi, extractErrorMessage, matchingApi } from '../services/api';
import type { RecommendedPartner } from '../types';

export const MatchesPage: React.FC = () => {
  const [matches, setMatches] = useState<RecommendedPartner[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [subjectFilter, setSubjectFilter] = useState('');
  const [skillFilter, setSkillFilter] = useState('');
  const [sendingId, setSendingId] = useState<number | null>(null);
  const [toast, setToast] = useState('');

  const fetchMatches = async () => {
    setLoading(true);
    setError('');
    try {
      const data = await matchingApi.getRecommendations({
        subject: subjectFilter || undefined,
        skill_level: skillFilter || undefined,
      });
      setMatches(data);
    } catch (err) {
      setError(extractErrorMessage(err, 'Failed to load recommendations'));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchMatches();
  }, [subjectFilter, skillFilter]);

  const handleSendRequest = async (partner: RecommendedPartner) => {
    setSendingId(partner.user_id);
    setToast('');
    try {
      await collaborationsApi.send(
        partner.user_id,
        `Hi ${partner.full_name.split(' ')[0]}! We have a ${partner.compatibility_score}% study match. Let's collaborate!`
      );
      setMatches((prev) =>
        prev.map((m) =>
          m.user_id === partner.user_id ? { ...m, connection_status: 'pending_sent' } : m
        )
      );
      setToast(`Collaboration request sent to ${partner.full_name}!`);
    } catch (err) {
      setError(extractErrorMessage(err, 'Could not send request'));
    } finally {
      setSendingId(null);
    }
  };

  return (
    <div className="space-y-6">
      <div className="bg-white p-6 rounded-2xl border border-slate-200/80 shadow-sm flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
        <div>
          <div className="inline-flex items-center gap-1.5 text-xs font-semibold text-indigo-600 uppercase tracking-wider">
            <Sparkles className="w-3.5 h-3.5" /> Dynamic Recommendation Engine
          </div>
          <h1 className="text-2xl font-bold text-slate-900 mt-1">Smart Study Partner Matches</h1>
          <p className="text-sm text-slate-500 mt-0.5">
            Scored live: Subject (30%) • Goals (25%) • Availability (20%) • Skill (15%) • Preference (10%)
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-3">
          <div className="flex items-center gap-2 text-xs text-slate-500">
            <Filter className="w-4 h-4" /> Filters:
          </div>
          <select
            value={subjectFilter}
            onChange={(e) => setSubjectFilter(e.target.value)}
            className="px-3 py-2 rounded-xl border border-slate-200 text-sm bg-white focus:outline-none focus:border-indigo-500"
          >
            <option value="">All Subjects</option>
            {['Python', 'Machine Learning', 'Generative AI', 'Data Science', 'Web Development', 'Java', 'SQL', 'AWS'].map(
              (s) => (
                <option key={s} value={s}>
                  {s}
                </option>
              )
            )}
          </select>
          <select
            value={skillFilter}
            onChange={(e) => setSkillFilter(e.target.value)}
            className="px-3 py-2 rounded-xl border border-slate-200 text-sm bg-white focus:outline-none focus:border-indigo-500"
          >
            <option value="">All Skill Levels</option>
            <option value="Beginner">Beginner</option>
            <option value="Intermediate">Intermediate</option>
            <option value="Advanced">Advanced</option>
          </select>
        </div>
      </div>

      {toast && (
        <div className="p-4 rounded-xl bg-emerald-50 border border-emerald-200 text-emerald-700 text-sm">
          {toast}
        </div>
      )}
      {error && (
        <div className="p-4 rounded-xl bg-rose-50 border border-rose-200 text-rose-700 text-sm">
          {error}
        </div>
      )}

      {loading ? (
        <div className="grid md:grid-cols-2 gap-5">
          {[1, 2, 3, 4].map((i) => (
            <div key={i} className="h-64 bg-slate-200 rounded-2xl animate-pulse" />
          ))}
        </div>
      ) : matches.length === 0 ? (
        <div className="bg-white p-12 rounded-2xl border border-slate-200 text-center">
          <Sparkles className="w-10 h-10 text-slate-300 mx-auto mb-3" />
          <h3 className="text-lg font-bold text-slate-800">No matching students found</h3>
          <p className="text-sm text-slate-500 mt-1">
            Try clearing your filters or adding more subjects in Study Preferences.
          </p>
        </div>
      ) : (
        <div className="grid md:grid-cols-2 gap-5">
          {matches.map((p) => (
            <div
              key={p.user_id}
              className="bg-white p-6 rounded-2xl border border-slate-200/80 shadow-sm hover:shadow-md transition flex flex-col justify-between gap-4"
            >
              <div className="space-y-4">
                <div className="flex items-start justify-between gap-3">
                  <div className="flex items-center gap-3">
                    <div className="w-12 h-12 rounded-2xl bg-indigo-50 text-indigo-700 font-bold flex items-center justify-center text-sm border border-indigo-100">
                      {p.full_name
                        .split(' ')
                        .map((n) => n[0])
                        .join('')
                        .slice(0, 2)}
                    </div>
                    <div>
                      <h2 className="text-base font-bold text-slate-900">{p.full_name}</h2>
                      <p className="text-xs text-slate-500">
                        {p.college || 'University'} • {p.academic_year} • {p.skill_level}
                      </p>
                    </div>
                  </div>
                  <div className="text-right shrink-0">
                    <span className="inline-block px-3 py-1 rounded-full bg-indigo-600 text-white text-xs font-bold shadow-sm">
                      {p.compatibility_score}% Match
                    </span>
                  </div>
                </div>

                <p className="text-xs text-slate-600 bg-slate-50 p-3 rounded-xl border border-slate-100 leading-relaxed">
                  {p.explanation}
                </p>

                {/* 5-Factor Compatibility Breakdown */}
                <div className="grid grid-cols-2 gap-x-4 gap-y-2 text-[11px]">
                  {[
                    { label: 'Subjects (30%)', val: p.breakdown.subject_similarity },
                    { label: 'Goals (25%)', val: p.breakdown.goal_similarity },
                    { label: 'Availability (20%)', val: p.breakdown.availability_overlap },
                    { label: 'Skill (15%)', val: p.breakdown.skill_compatibility },
                  ].map((item) => (
                    <div key={item.label}>
                      <div className="flex justify-between text-slate-600 mb-0.5">
                        <span>{item.label}</span>
                        <span className="font-semibold">{item.val}%</span>
                      </div>
                      <div className="h-1.5 rounded-full bg-slate-100 overflow-hidden">
                        <div
                          className="h-full rounded-full bg-indigo-500"
                          style={{ width: `${Math.min(100, item.val)}%` }}
                        />
                      </div>
                    </div>
                  ))}
                </div>

                {/* Shared Subjects & Availability */}
                <div className="space-y-2">
                  {p.shared_subjects.length > 0 && (
                    <div className="flex flex-wrap items-center gap-1.5">
                      <span className="text-[11px] font-semibold text-slate-500">Shared:</span>
                      {p.shared_subjects.map((s) => (
                        <span
                          key={s}
                          className="px-2 py-0.5 rounded-md bg-indigo-50 text-indigo-700 text-[11px] font-medium"
                        >
                          {s}
                        </span>
                      ))}
                    </div>
                  )}
                  {p.overlapping_days.length > 0 && (
                    <div className="flex items-center gap-1.5 text-[11px] text-slate-600">
                      <Clock className="w-3.5 h-3.5 text-slate-400" />
                      <span>
                        Overlapping: {p.overlapping_days.join(', ')}
                        {p.overlapping_slots.length > 0 ? ` (${p.overlapping_slots.join(', ')})` : ''}
                      </span>
                    </div>
                  )}
                </div>
              </div>

              <div className="pt-3 border-t border-slate-100 flex items-center justify-between">
                <span className="text-xs text-slate-500 capitalize">
                  {p.learning_mode} • {p.collaboration_style.replace('_', ' ')}
                </span>

                {p.connection_status === 'accepted' ? (
                  <span className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-emerald-50 text-emerald-700 text-xs font-semibold">
                    <Check className="w-3.5 h-3.5" /> Connected
                  </span>
                ) : p.connection_status === 'pending_sent' ? (
                  <span className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-amber-50 text-amber-700 text-xs font-semibold">
                    <Send className="w-3.5 h-3.5" /> Request Sent
                  </span>
                ) : p.connection_status === 'pending_received' ? (
                  <span className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-sky-50 text-sky-700 text-xs font-semibold">
                    Pending Your Reply
                  </span>
                ) : (
                  <button
                    onClick={() => handleSendRequest(p)}
                    disabled={sendingId === p.user_id}
                    className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-indigo-600 text-white text-xs font-semibold hover:bg-indigo-700 disabled:opacity-60 transition"
                  >
                    <UserPlus className="w-3.5 h-3.5" />
                    {sendingId === p.user_id ? 'Sending...' : 'Connect'}
                  </button>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
