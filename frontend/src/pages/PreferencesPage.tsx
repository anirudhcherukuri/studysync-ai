import React, { useEffect, useState } from 'react';
import { CheckCircle2, Loader2, Save, Sliders } from 'lucide-react';
import { TagInput } from '../components/TagInput';
import { extractErrorMessage, profileApi } from '../services/api';
import type { StudentPreference } from '../types';

const DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];
const SLOTS = ['Morning', 'Afternoon', 'Evening', 'Night'];

export const PreferencesPage: React.FC = () => {
  const [pref, setPref] = useState<StudentPreference | null>(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');

  useEffect(() => {
    profileApi
      .getPreferences()
      .then(setPref)
      .catch((err) => setError(extractErrorMessage(err, 'Failed to load preferences')))
      .finally(() => setLoading(false));
  }, []);

  const toggleItem = (field: 'available_days' | 'available_slots', value: string) => {
    if (!pref) return;
    const current = pref[field];
    const next = current.includes(value)
      ? current.filter((v) => v !== value)
      : [...current, value];
    setPref({ ...pref, [field]: next });
  };

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!pref) return;
    setSaving(true);
    setMessage('');
    setError('');
    try {
      const updated = await profileApi.updatePreferences({
        subjects: pref.subjects,
        learning_goals: pref.learning_goals,
        skill_level: pref.skill_level,
        available_days: pref.available_days,
        available_slots: pref.available_slots,
        preferred_group_size: pref.preferred_group_size,
        learning_mode: pref.learning_mode,
        collaboration_style: pref.collaboration_style,
      });
      setPref(updated);
      setMessage('Study preferences saved! Your Smart Matches will update immediately.');
    } catch (err) {
      setError(extractErrorMessage(err, 'Failed to save preferences'));
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return <div className="h-64 bg-slate-200 rounded-2xl animate-pulse" />;
  }

  if (!pref) {
    return <div className="p-6 rounded-2xl bg-rose-50 text-rose-700">{error}</div>;
  }

  return (
    <div className="max-w-4xl space-y-6">
      <div className="bg-white p-6 rounded-2xl border border-slate-200/80 shadow-sm flex items-center gap-4">
        <div className="w-12 h-12 rounded-2xl bg-indigo-50 text-indigo-600 flex items-center justify-center">
          <Sliders className="w-6 h-6" />
        </div>
        <div>
          <h1 className="text-xl font-bold text-slate-900">Study Preferences</h1>
          <p className="text-sm text-slate-500">
            Configure your matching criteria used by the Smart Matching Engine
          </p>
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

      <form onSubmit={handleSave} className="bg-white p-6 rounded-2xl border border-slate-200/80 shadow-sm space-y-6">
        <TagInput
          label="Subjects of Interest (30% Match Weight)"
          values={pref.subjects}
          onChange={(subjects) => setPref({ ...pref, subjects })}
          placeholder="Add subject..."
          suggestions={['Python', 'Machine Learning', 'Generative AI', 'Data Science', 'Web Development', 'Java', 'SQL', 'AWS']}
        />

        <TagInput
          label="Learning Goals (25% Match Weight)"
          values={pref.learning_goals}
          onChange={(learning_goals) => setPref({ ...pref, learning_goals })}
          placeholder="Add learning goal..."
          suggestions={[
            'Build end-to-end ML models',
            'Master RAG architectures',
            'Prepare for AI internships',
            'Master SQL window functions',
          ]}
        />

        <div className="space-y-2">
          <label className="block text-sm font-medium text-slate-700">
            Available Weekdays (20% Match Weight)
          </label>
          <div className="flex flex-wrap gap-2">
            {DAYS.map((day) => {
              const active = pref.available_days.includes(day);
              return (
                <button
                  key={day}
                  type="button"
                  onClick={() => toggleItem('available_days', day)}
                  className={`px-3.5 py-2 rounded-xl text-xs font-semibold border transition ${
                    active
                      ? 'bg-indigo-600 text-white border-indigo-600 shadow-sm'
                      : 'bg-white text-slate-600 border-slate-200 hover:bg-slate-50'
                  }`}
                >
                  {day}
                </button>
              );
            })}
          </div>
        </div>

        <div className="space-y-2">
          <label className="block text-sm font-medium text-slate-700">Available Time Slots</label>
          <div className="flex flex-wrap gap-2">
            {SLOTS.map((slot) => {
              const active = pref.available_slots.includes(slot);
              return (
                <button
                  key={slot}
                  type="button"
                  onClick={() => toggleItem('available_slots', slot)}
                  className={`px-3.5 py-2 rounded-xl text-xs font-semibold border transition ${
                    active
                      ? 'bg-slate-900 text-white border-slate-900 shadow-sm'
                      : 'bg-white text-slate-600 border-slate-200 hover:bg-slate-50'
                  }`}
                >
                  {slot}
                </button>
              );
            })}
          </div>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">
              Skill Level (15% Weight)
            </label>
            <select
              value={pref.skill_level}
              onChange={(e) => setPref({ ...pref, skill_level: e.target.value })}
              className="w-full px-3.5 py-2.5 rounded-xl border border-slate-200 text-sm bg-white focus:outline-none focus:border-indigo-500"
            >
              <option>Beginner</option>
              <option>Intermediate</option>
              <option>Advanced</option>
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">
              Learning Mode (10% Weight)
            </label>
            <select
              value={pref.learning_mode}
              onChange={(e) =>
                setPref({ ...pref, learning_mode: e.target.value as 'group' | 'individual' | 'hybrid' })
              }
              className="w-full px-3.5 py-2.5 rounded-xl border border-slate-200 text-sm bg-white focus:outline-none focus:border-indigo-500"
            >
              <option value="group">Group Learning</option>
              <option value="individual">1-on-1 / Individual</option>
              <option value="hybrid">Hybrid</option>
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">
              Collaboration Style
            </label>
            <select
              value={pref.collaboration_style}
              onChange={(e) => setPref({ ...pref, collaboration_style: e.target.value })}
              className="w-full px-3.5 py-2.5 rounded-xl border border-slate-200 text-sm bg-white focus:outline-none focus:border-indigo-500"
            >
              <option value="project_based">Project-Based</option>
              <option value="discussion">Discussion & Q&A</option>
              <option value="structured">Structured Syllabus</option>
              <option value="peer_review">Peer Review</option>
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">
              Preferred Group Size
            </label>
            <input
              type="number"
              min={2}
              max={12}
              value={pref.preferred_group_size}
              onChange={(e) => setPref({ ...pref, preferred_group_size: Number(e.target.value) || 4 })}
              className="w-full px-3.5 py-2.5 rounded-xl border border-slate-200 text-sm focus:outline-none focus:border-indigo-500"
            />
          </div>
        </div>

        <div className="pt-2 flex justify-end">
          <button
            type="submit"
            disabled={saving}
            className="inline-flex items-center gap-2 px-6 py-2.5 rounded-xl bg-indigo-600 text-white text-sm font-semibold hover:bg-indigo-700 disabled:opacity-60 transition shadow-sm"
          >
            {saving ? <Loader2 className="w-4 h-4 animate-spin" /> : <Save className="w-4 h-4" />}
            Save Preferences
          </button>
        </div>
      </form>
    </div>
  );
};
