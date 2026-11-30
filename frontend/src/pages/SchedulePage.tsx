import React, { useEffect, useState } from 'react';
import { Calendar, CheckCircle2, Edit3, Plus, Trash2, X } from 'lucide-react';
import { extractErrorMessage, groupsApi, sessionsApi } from '../services/api';
import type { StudyGroup, StudySession } from '../types';

export const SchedulePage: React.FC = () => {
  const [sessions, setSessions] = useState<StudySession[]>([]);
  const [groups, setGroups] = useState<StudyGroup[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [showModal, setShowModal] = useState(false);
  const [editing, setEditing] = useState<StudySession | null>(null);

  const today = new Date().toISOString().slice(0, 10);
  const [form, setForm] = useState({
    title: '',
    subject: 'Python',
    description: '',
    session_date: today,
    start_time: '18:00',
    end_time: '19:30',
    duration_hours: 1.5,
    group_id: '' as string,
  });

  const loadData = async () => {
    setLoading(true);
    try {
      const [sData, gData] = await Promise.all([sessionsApi.list(), groupsApi.list()]);
      setSessions(sData);
      setGroups(gData);
    } catch (err) {
      setError(extractErrorMessage(err, 'Failed to load study schedule'));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const openCreate = () => {
    setEditing(null);
    setForm({
      title: '',
      subject: 'Python',
      description: '',
      session_date: today,
      start_time: '18:00',
      end_time: '19:30',
      duration_hours: 1.5,
      group_id: '',
    });
    setShowModal(true);
  };

  const openEdit = (s: StudySession) => {
    setEditing(s);
    setForm({
      title: s.title,
      subject: s.subject,
      description: s.description,
      session_date: s.session_date,
      start_time: s.start_time,
      end_time: s.end_time,
      duration_hours: s.duration_hours,
      group_id: s.group_id ? String(s.group_id) : '',
    });
    setShowModal(true);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    try {
      const payload = {
        ...form,
        group_id: form.group_id ? Number(form.group_id) : null,
      };
      if (editing) {
        await sessionsApi.update(editing.id, payload);
      } else {
        await sessionsApi.create(payload);
      }
      setShowModal(false);
      loadData();
    } catch (err) {
      setError(extractErrorMessage(err, 'Failed to save session'));
    }
  };

  const handleComplete = async (s: StudySession) => {
    try {
      await sessionsApi.update(s.id, { status: 'completed' });
      loadData();
    } catch (err) {
      setError(extractErrorMessage(err, 'Failed to mark completed'));
    }
  };

  const handleDelete = async (id: number) => {
    try {
      await sessionsApi.remove(id);
      loadData();
    } catch (err) {
      setError(extractErrorMessage(err, 'Failed to delete session'));
    }
  };

  return (
    <div className="space-y-6">
      <div className="bg-white p-6 rounded-2xl border border-slate-200/80 shadow-sm flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Study Schedule</h1>
          <p className="text-sm text-slate-500 mt-1">
            Plan upcoming solo or group sessions; completing a session automatically logs your study hours
          </p>
        </div>
        <button
          onClick={openCreate}
          className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-indigo-600 text-white text-sm font-semibold hover:bg-indigo-700 transition shadow-sm"
        >
          <Plus className="w-4 h-4" /> New Study Session
        </button>
      </div>

      {error && (
        <div className="p-4 rounded-xl bg-rose-50 border border-rose-200 text-rose-700 text-sm">
          {error}
        </div>
      )}

      {loading ? (
        <div className="h-56 bg-slate-200 rounded-2xl animate-pulse" />
      ) : sessions.length === 0 ? (
        <div className="bg-white p-12 rounded-2xl border border-slate-200 text-center">
          <Calendar className="w-10 h-10 text-slate-300 mx-auto mb-3" />
          <p className="text-slate-600 font-medium">No study sessions scheduled yet.</p>
        </div>
      ) : (
        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
          {sessions.map((s) => (
            <div
              key={s.id}
              className="bg-white p-5 rounded-2xl border border-slate-200/80 shadow-sm flex flex-col justify-between gap-4"
            >
              <div className="space-y-2.5">
                <div className="flex items-center justify-between gap-2">
                  <span className="px-2.5 py-0.5 rounded-md bg-indigo-50 text-indigo-700 text-xs font-semibold">
                    {s.subject}
                  </span>
                  <span
                    className={`px-2.5 py-0.5 rounded-full text-[11px] font-semibold capitalize ${
                      s.status === 'completed'
                        ? 'bg-emerald-50 text-emerald-700'
                        : s.status === 'cancelled'
                        ? 'bg-slate-100 text-slate-500'
                        : 'bg-amber-50 text-amber-700'
                    }`}
                  >
                    {s.status}
                  </span>
                </div>
                <h3 className="text-base font-bold text-slate-900">{s.title}</h3>
                {s.description && <p className="text-xs text-slate-600">{s.description}</p>}
                <div className="text-xs text-slate-500 space-y-1 pt-1">
                  <p>
                    <strong>Date:</strong> {s.session_date}
                  </p>
                  <p>
                    <strong>Time:</strong> {s.start_time} – {s.end_time} ({s.duration_hours}h)
                  </p>
                  {s.group_name && (
                    <p>
                      <strong>Group:</strong> {s.group_name}
                    </p>
                  )}
                </div>
              </div>

              <div className="pt-3 border-t border-slate-100 flex items-center justify-between gap-2">
                {s.status === 'scheduled' ? (
                  <button
                    onClick={() => handleComplete(s)}
                    className="inline-flex items-center gap-1 text-xs font-semibold text-emerald-600 hover:text-emerald-700"
                  >
                    <CheckCircle2 className="w-4 h-4" /> Mark Completed
                  </button>
                ) : (
                  <span className="text-xs text-slate-400">Logged to progress</span>
                )}
                <div className="flex items-center gap-1.5">
                  <button
                    onClick={() => openEdit(s)}
                    className="p-1.5 rounded-lg text-slate-500 hover:bg-slate-100 hover:text-slate-800"
                    title="Edit session"
                  >
                    <Edit3 className="w-4 h-4" />
                  </button>
                  <button
                    onClick={() => handleDelete(s.id)}
                    className="p-1.5 rounded-lg text-rose-500 hover:bg-rose-50"
                    title="Delete session"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {showModal && (
        <div className="fixed inset-0 z-50 bg-slate-900/50 flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl max-w-lg w-full p-6 shadow-xl space-y-4">
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-bold text-slate-900">
                {editing ? 'Edit Study Session' : 'Schedule Study Session'}
              </h2>
              <button onClick={() => setShowModal(false)} className="text-slate-400 hover:text-slate-700">
                <X className="w-5 h-5" />
              </button>
            </div>
            <form onSubmit={handleSubmit} className="space-y-3.5">
              <input
                type="text"
                required
                placeholder="Session Title"
                value={form.title}
                onChange={(e) => setForm({ ...form, title: e.target.value })}
                className="w-full px-3.5 py-2.5 rounded-xl border border-slate-200 text-sm"
              />
              <div className="grid grid-cols-2 gap-3">
                <input
                  type="text"
                  required
                  placeholder="Subject"
                  value={form.subject}
                  onChange={(e) => setForm({ ...form, subject: e.target.value })}
                  className="w-full px-3.5 py-2.5 rounded-xl border border-slate-200 text-sm"
                />
                <select
                  value={form.group_id}
                  onChange={(e) => setForm({ ...form, group_id: e.target.value })}
                  className="w-full px-3.5 py-2.5 rounded-xl border border-slate-200 text-sm bg-white"
                >
                  <option value="">Solo Session</option>
                  {groups.map((g) => (
                    <option key={g.id} value={g.id}>
                      {g.name}
                    </option>
                  ))}
                </select>
              </div>
              <div className="grid grid-cols-3 gap-3">
                <input
                  type="date"
                  required
                  value={form.session_date}
                  onChange={(e) => setForm({ ...form, session_date: e.target.value })}
                  className="w-full px-3 py-2.5 rounded-xl border border-slate-200 text-sm"
                />
                <input
                  type="time"
                  required
                  value={form.start_time}
                  onChange={(e) => setForm({ ...form, start_time: e.target.value })}
                  className="w-full px-3 py-2.5 rounded-xl border border-slate-200 text-sm"
                />
                <input
                  type="time"
                  required
                  value={form.end_time}
                  onChange={(e) => setForm({ ...form, end_time: e.target.value })}
                  className="w-full px-3 py-2.5 rounded-xl border border-slate-200 text-sm"
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-600 mb-1">Duration (hours)</label>
                <input
                  type="number"
                  step="0.5"
                  min="0.5"
                  max="12"
                  value={form.duration_hours}
                  onChange={(e) => setForm({ ...form, duration_hours: Number(e.target.value) })}
                  className="w-full px-3.5 py-2 rounded-xl border border-slate-200 text-sm"
                />
              </div>
              <textarea
                rows={2}
                placeholder="Notes or agenda..."
                value={form.description}
                onChange={(e) => setForm({ ...form, description: e.target.value })}
                className="w-full px-3.5 py-2.5 rounded-xl border border-slate-200 text-sm"
              />
              <div className="flex justify-end gap-2 pt-2">
                <button
                  type="button"
                  onClick={() => setShowModal(false)}
                  className="px-4 py-2 rounded-xl text-sm font-semibold text-slate-600 hover:bg-slate-100"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-5 py-2 rounded-xl bg-indigo-600 text-white text-sm font-semibold hover:bg-indigo-700"
                >
                  {editing ? 'Update Session' : 'Create Session'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
