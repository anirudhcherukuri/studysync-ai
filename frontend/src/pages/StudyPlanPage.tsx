import React, { useState } from 'react';
import { CheckCircle2, Loader2, Sparkles, Users, Wand2 } from 'lucide-react';
import { extractErrorMessage, studyPlanApi } from '../services/api';
import type { StudyPlan } from '../types';

export const StudyPlanPage: React.FC = () => {
  const [subject, setSubject] = useState('Generative AI');
  const [learningGoal, setLearningGoal] = useState('Build a local RAG study assistant');
  const [skillLevel, setSkillLevel] = useState<'Beginner' | 'Intermediate' | 'Advanced'>('Intermediate');
  const [dailyHours, setDailyHours] = useState(2);
  const [plan, setPlan] = useState<StudyPlan | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleGenerate = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    try {
      const data = await studyPlanApi.generate({
        subject,
        learning_goal: learningGoal,
        skill_level: skillLevel,
        daily_hours: dailyHours,
      });
      setPlan(data);
    } catch (err) {
      setError(extractErrorMessage(err, 'Failed to generate study plan'));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="bg-white p-6 rounded-2xl border border-slate-200/80 shadow-sm">
        <div className="inline-flex items-center gap-1.5 text-xs font-semibold text-indigo-600 uppercase tracking-wider">
          <Wand2 className="w-3.5 h-3.5" /> Local Modular AI Engine
        </div>
        <h1 className="text-2xl font-bold text-slate-900 mt-1">7-Day AI Study Plan Generator</h1>
        <p className="text-sm text-slate-500 mt-1">
          Generates structured daily topics, solo practice, group study activities, and milestones—100% locally.
        </p>
      </div>

      <form
        onSubmit={handleGenerate}
        className="bg-white p-6 rounded-2xl border border-slate-200/80 shadow-sm grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4 items-end"
      >
        <div>
          <label className="block text-xs font-semibold text-slate-600 mb-1">Subject</label>
          <input
            type="text"
            required
            value={subject}
            onChange={(e) => setSubject(e.target.value)}
            placeholder="e.g., Python, Machine Learning"
            className="w-full px-3.5 py-2.5 rounded-xl border border-slate-200 text-sm"
          />
        </div>
        <div className="lg:col-span-2">
          <label className="block text-xs font-semibold text-slate-600 mb-1">Learning Goal</label>
          <input
            type="text"
            required
            value={learningGoal}
            onChange={(e) => setLearningGoal(e.target.value)}
            placeholder="What do you want to achieve in 7 days?"
            className="w-full px-3.5 py-2.5 rounded-xl border border-slate-200 text-sm"
          />
        </div>
        <div>
          <label className="block text-xs font-semibold text-slate-600 mb-1">Skill Level</label>
          <select
            value={skillLevel}
            onChange={(e) => setSkillLevel(e.target.value as 'Beginner' | 'Intermediate' | 'Advanced')}
            className="w-full px-3.5 py-2.5 rounded-xl border border-slate-200 text-sm bg-white"
          >
            <option value="Beginner">Beginner</option>
            <option value="Intermediate">Intermediate</option>
            <option value="Advanced">Advanced</option>
          </select>
        </div>
        <div>
          <button
            type="submit"
            disabled={loading}
            className="w-full flex items-center justify-center gap-2 py-2.5 px-4 rounded-xl bg-indigo-600 text-white text-sm font-semibold hover:bg-indigo-700 disabled:opacity-60 transition shadow-sm"
          >
            {loading ? <Loader2 className="w-4 h-4 animate-spin" /> : <Sparkles className="w-4 h-4" />}
            Generate Plan
          </button>
        </div>
      </form>

      {error && (
        <div className="p-4 rounded-xl bg-rose-50 border border-rose-200 text-rose-700 text-sm">
          {error}
        </div>
      )}

      {plan && (
        <div className="space-y-6">
          <div className="bg-slate-900 text-white p-6 rounded-2xl shadow-sm space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <h2 className="text-lg font-bold">
                {plan.subject} ({plan.skill_level}) — 7-Day Study Roadmap
              </h2>
              <span className="px-3 py-1 rounded-full bg-indigo-600/30 border border-indigo-400/30 text-indigo-200 text-xs font-semibold">
                Provider: {plan.provider}
              </span>
            </div>
            <p className="text-sm text-slate-300">{plan.overview}</p>
            <div className="grid sm:grid-cols-3 gap-3 pt-2">
              {plan.milestones.map((m, idx) => (
                <div key={idx} className="p-3 rounded-xl bg-slate-800/80 border border-slate-700 flex items-start gap-2">
                  <CheckCircle2 className="w-4 h-4 text-indigo-400 shrink-0 mt-0.5" />
                  <span className="text-xs text-slate-200">{m}</span>
                </div>
              ))}
            </div>
          </div>

          <div className="grid md:grid-cols-2 gap-4">
            {plan.days.map((d) => (
              <div
                key={d.day}
                className="bg-white p-5 rounded-2xl border border-slate-200/80 shadow-sm space-y-3"
              >
                <div className="flex items-center justify-between">
                  <h3 className="text-base font-bold text-slate-900">{d.title}</h3>
                  <span className="text-xs font-semibold px-2.5 py-0.5 rounded-md bg-slate-100 text-slate-600">
                    {d.estimated_hours}h
                  </span>
                </div>
                <div className="flex flex-wrap gap-1.5">
                  {d.topics.map((t, i) => (
                    <span
                      key={i}
                      className="px-2.5 py-0.5 rounded-md bg-indigo-50 text-indigo-700 text-xs font-medium"
                    >
                      {t}
                    </span>
                  ))}
                </div>
                <div className="text-xs text-slate-600 space-y-2 pt-1">
                  <p>
                    <strong className="text-slate-800">Solo Practice:</strong> {d.practice_activity}
                  </p>
                  <p className="flex items-start gap-1.5">
                    <Users className="w-3.5 h-3.5 text-indigo-600 shrink-0 mt-0.5" />
                    <span>
                      <strong className="text-slate-800">Group Activity:</strong> {d.group_activity}
                    </span>
                  </p>
                  <p className="text-emerald-700 font-medium">Milestone: {d.milestone}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};
