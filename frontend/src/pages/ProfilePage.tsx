import React, { useEffect, useState } from 'react';
import { CheckCircle2, Loader2, Save, UserCircle } from 'lucide-react';
import { TagInput } from '../components/TagInput';
import { extractErrorMessage, profileApi } from '../services/api';
import type { StudentProfile } from '../types';

const SUBJECT_SUGGESTIONS = [
  'Python',
  'Machine Learning',
  'Generative AI',
  'Data Science',
  'Web Development',
  'Java',
  'SQL',
  'AWS',
];

export const ProfilePage: React.FC = () => {
  const [profile, setProfile] = useState<StudentProfile | null>(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');

  useEffect(() => {
    profileApi
      .getProfile()
      .then(setProfile)
      .catch((err) => setError(extractErrorMessage(err, 'Failed to load profile')))
      .finally(() => setLoading(false));
  }, []);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!profile) return;
    setSaving(true);
    setMessage('');
    setError('');
    try {
      const updated = await profileApi.updateProfile({
        full_name: profile.full_name,
        college: profile.college,
        degree: profile.degree,
        academic_year: profile.academic_year,
        bio: profile.bio,
        avatar_url: profile.avatar_url,
        skills: profile.skills,
        subjects: profile.subjects,
        learning_goals: profile.learning_goals,
        skill_level: profile.skill_level,
      });
      setProfile(updated);
      setMessage('Profile updated successfully!');
    } catch (err) {
      setError(extractErrorMessage(err, 'Failed to save profile'));
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return <div className="h-64 bg-slate-200 rounded-2xl animate-pulse" />;
  }

  if (!profile) {
    return <div className="p-6 rounded-2xl bg-rose-50 text-rose-700">{error}</div>;
  }

  return (
    <div className="max-w-4xl space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 bg-white p-6 rounded-2xl border border-slate-200/80 shadow-sm">
        <div className="flex items-center gap-4">
          <div className="w-14 h-14 rounded-2xl bg-indigo-50 text-indigo-600 flex items-center justify-center overflow-hidden border border-indigo-100">
            {profile.avatar_url ? (
              <img src={profile.avatar_url} alt={profile.full_name} className="w-full h-full object-cover" />
            ) : (
              <UserCircle className="w-8 h-8" />
            )}
          </div>
          <div>
            <h1 className="text-xl font-bold text-slate-900">Student Profile</h1>
            <p className="text-sm text-slate-500">
              Manage your academic identity, skills, and learning goals
            </p>
          </div>
        </div>
        <div className="text-right">
          <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">
            Completion
          </span>
          <p className="text-xl font-extrabold text-indigo-600">{profile.completion_percent}%</p>
        </div>
      </div>

      {message && (
        <div className="flex items-center gap-2 p-4 rounded-xl bg-emerald-50 border border-emerald-200 text-emerald-700 text-sm">
          <CheckCircle2 className="w-4 h-4 shrink-0" /> {message}
        </div>
      )}
      {error && (
        <div className="p-4 rounded-xl bg-rose-50 border border-rose-200 text-rose-700 text-sm">
          {error}
        </div>
      )}

      <form onSubmit={handleSave} className="bg-white p-6 rounded-2xl border border-slate-200/80 shadow-sm space-y-5">
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">Full Name</label>
            <input
              type="text"
              required
              value={profile.full_name}
              onChange={(e) => setProfile({ ...profile, full_name: e.target.value })}
              className="w-full px-3.5 py-2.5 rounded-xl border border-slate-200 text-sm focus:outline-none focus:border-indigo-500"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">Email</label>
            <input
              type="email"
              disabled
              value={profile.email}
              className="w-full px-3.5 py-2.5 rounded-xl border border-slate-200 bg-slate-50 text-slate-500 text-sm"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">College / University</label>
            <input
              type="text"
              value={profile.college}
              onChange={(e) => setProfile({ ...profile, college: e.target.value })}
              placeholder="e.g., Stanford University"
              className="w-full px-3.5 py-2.5 rounded-xl border border-slate-200 text-sm focus:outline-none focus:border-indigo-500"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">Degree / Major</label>
            <input
              type="text"
              value={profile.degree}
              onChange={(e) => setProfile({ ...profile, degree: e.target.value })}
              placeholder="e.g., B.S. Computer Science"
              className="w-full px-3.5 py-2.5 rounded-xl border border-slate-200 text-sm focus:outline-none focus:border-indigo-500"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">Academic Year</label>
            <select
              value={profile.academic_year}
              onChange={(e) => setProfile({ ...profile, academic_year: e.target.value })}
              className="w-full px-3.5 py-2.5 rounded-xl border border-slate-200 text-sm bg-white focus:outline-none focus:border-indigo-500"
            >
              <option>Freshman</option>
              <option>Sophomore</option>
              <option>Junior</option>
              <option>Senior</option>
              <option>Graduate</option>
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">Overall Skill Level</label>
            <select
              value={profile.skill_level}
              onChange={(e) => setProfile({ ...profile, skill_level: e.target.value })}
              className="w-full px-3.5 py-2.5 rounded-xl border border-slate-200 text-sm bg-white focus:outline-none focus:border-indigo-500"
            >
              <option>Beginner</option>
              <option>Intermediate</option>
              <option>Advanced</option>
            </select>
          </div>
        </div>

        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1">Profile Picture URL (Optional)</label>
          <input
            type="text"
            value={profile.avatar_url}
            onChange={(e) => setProfile({ ...profile, avatar_url: e.target.value })}
            placeholder="https://..."
            className="w-full px-3.5 py-2.5 rounded-xl border border-slate-200 text-sm focus:outline-none focus:border-indigo-500"
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1">Bio</label>
          <textarea
            rows={3}
            value={profile.bio}
            onChange={(e) => setProfile({ ...profile, bio: e.target.value })}
            placeholder="Share your study interests, projects, and what you look for in a study partner..."
            className="w-full px-3.5 py-2.5 rounded-xl border border-slate-200 text-sm focus:outline-none focus:border-indigo-500"
          />
        </div>

        <TagInput
          label="Technical & Academic Skills"
          values={profile.skills}
          onChange={(skills) => setProfile({ ...profile, skills })}
          placeholder="Add a skill (e.g., FastAPI, PyTorch)..."
          suggestions={['Python', 'FastAPI', 'React', 'TypeScript', 'SQL', 'PyTorch']}
        />

        <TagInput
          label="Core Subjects"
          values={profile.subjects}
          onChange={(subjects) => setProfile({ ...profile, subjects })}
          placeholder="Add a subject..."
          suggestions={SUBJECT_SUGGESTIONS}
        />

        <TagInput
          label="Learning Goals"
          values={profile.learning_goals}
          onChange={(learning_goals) => setProfile({ ...profile, learning_goals })}
          placeholder="Add a learning goal..."
          suggestions={[
            'Build end-to-end ML models',
            'Master RAG architectures',
            'Build full-stack SaaS apps',
            'Ace data science interviews',
          ]}
        />

        <div className="pt-2 flex justify-end">
          <button
            type="submit"
            disabled={saving}
            className="inline-flex items-center gap-2 px-6 py-2.5 rounded-xl bg-indigo-600 text-white text-sm font-semibold hover:bg-indigo-700 disabled:opacity-60 transition shadow-sm"
          >
            {saving ? <Loader2 className="w-4 h-4 animate-spin" /> : <Save className="w-4 h-4" />}
            Save Profile
          </button>
        </div>
      </form>
    </div>
  );
};
