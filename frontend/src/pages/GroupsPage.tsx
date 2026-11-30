import React, { useEffect, useState } from 'react';
import { Edit3, LogOut, Plus, UserPlus, Users, X } from 'lucide-react';
import { extractErrorMessage, groupsApi } from '../services/api';
import type { StudyGroup } from '../types';

export const GroupsPage: React.FC = () => {
  const [groups, setGroups] = useState<StudyGroup[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [tab, setTab] = useState<'all' | 'mine'>('all');
  const [showCreate, setShowCreate] = useState(false);
  const [editingGroup, setEditingGroup] = useState<StudyGroup | null>(null);
  const [viewingGroup, setViewingGroup] = useState<StudyGroup | null>(null);

  const [form, setForm] = useState({
    name: '',
    subject: 'Python',
    description: '',
    learning_goal: '',
    skill_level: 'Intermediate',
    max_members: 5,
    progress_percent: 0,
  });

  const loadGroups = async () => {
    setLoading(true);
    try {
      const data = await groupsApi.list({ mine_only: tab === 'mine' });
      setGroups(data);
    } catch (err) {
      setError(extractErrorMessage(err, 'Failed to load study groups'));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadGroups();
  }, [tab]);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    try {
      await groupsApi.create(form);
      setShowCreate(false);
      setForm({
        name: '',
        subject: 'Python',
        description: '',
        learning_goal: '',
        skill_level: 'Intermediate',
        max_members: 5,
        progress_percent: 0,
      });
      loadGroups();
    } catch (err) {
      setError(extractErrorMessage(err, 'Could not create group'));
    }
  };

  const handleUpdate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!editingGroup) return;
    try {
      await groupsApi.update(editingGroup.id, {
        name: editingGroup.name,
        subject: editingGroup.subject,
        description: editingGroup.description,
        learning_goal: editingGroup.learning_goal,
        skill_level: editingGroup.skill_level,
        max_members: editingGroup.max_members,
        progress_percent: editingGroup.progress_percent,
      });
      setEditingGroup(null);
      loadGroups();
    } catch (err) {
      setError(extractErrorMessage(err, 'Could not update group'));
    }
  };

  const handleJoin = async (id: number) => {
    try {
      await groupsApi.join(id);
      loadGroups();
    } catch (err) {
      setError(extractErrorMessage(err, 'Could not join group'));
    }
  };

  const handleLeave = async (id: number) => {
    try {
      await groupsApi.leave(id);
      loadGroups();
    } catch (err) {
      setError(extractErrorMessage(err, 'Could not leave group'));
    }
  };

  return (
    <div className="space-y-6">
      <div className="bg-white p-6 rounded-2xl border border-slate-200/80 shadow-sm flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Study Group Management</h1>
          <p className="text-sm text-slate-500 mt-1">
            Create collaborative squads, manage capacity, and track shared goals
          </p>
        </div>
        <button
          onClick={() => setShowCreate(true)}
          className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-indigo-600 text-white text-sm font-semibold hover:bg-indigo-700 transition shadow-sm"
        >
          <Plus className="w-4 h-4" /> Create Study Group
        </button>
      </div>

      <div className="flex gap-2">
        <button
          onClick={() => setTab('all')}
          className={`px-4 py-2 rounded-xl text-sm font-semibold transition ${
            tab === 'all' ? 'bg-slate-900 text-white' : 'bg-white text-slate-600 border border-slate-200'
          }`}
        >
          All Groups
        </button>
        <button
          onClick={() => setTab('mine')}
          className={`px-4 py-2 rounded-xl text-sm font-semibold transition ${
            tab === 'mine' ? 'bg-slate-900 text-white' : 'bg-white text-slate-600 border border-slate-200'
          }`}
        >
          My Groups
        </button>
      </div>

      {error && (
        <div className="p-4 rounded-xl bg-rose-50 border border-rose-200 text-rose-700 text-sm">
          {error}
        </div>
      )}

      {loading ? (
        <div className="grid md:grid-cols-2 gap-5">
          {[1, 2].map((i) => (
            <div key={i} className="h-52 bg-slate-200 rounded-2xl animate-pulse" />
          ))}
        </div>
      ) : groups.length === 0 ? (
        <div className="bg-white p-12 rounded-2xl border border-slate-200 text-center">
          <Users className="w-10 h-10 text-slate-300 mx-auto mb-3" />
          <p className="text-slate-600 font-medium">No study groups found here yet.</p>
        </div>
      ) : (
        <div className="grid md:grid-cols-2 gap-5">
          {groups.map((g) => (
            <div
              key={g.id}
              className="bg-white p-6 rounded-2xl border border-slate-200/80 shadow-sm flex flex-col justify-between gap-4"
            >
              <div className="space-y-3">
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <span className="px-2.5 py-0.5 rounded-md bg-indigo-50 text-indigo-700 text-xs font-semibold">
                      {g.subject}
                    </span>
                    <h2 className="mt-2 text-lg font-bold text-slate-900">{g.name}</h2>
                  </div>
                  <span className="text-xs font-semibold text-slate-500 bg-slate-100 px-2.5 py-1 rounded-lg">
                    {g.member_count} / {g.max_members} members
                  </span>
                </div>
                <p className="text-sm text-slate-600">{g.description}</p>
                {g.learning_goal && (
                  <p className="text-xs text-slate-500">
                    <strong className="text-slate-700">Goal:</strong> {g.learning_goal}
                  </p>
                )}

                <div>
                  <div className="flex justify-between text-xs text-slate-600 mb-1">
                    <span>Group Progress</span>
                    <span className="font-semibold">{g.progress_percent}%</span>
                  </div>
                  <div className="h-2 rounded-full bg-slate-100 overflow-hidden">
                    <div
                      className="h-full rounded-full bg-indigo-600 transition-all"
                      style={{ width: `${g.progress_percent}%` }}
                    />
                  </div>
                </div>
              </div>

              <div className="pt-3 border-t border-slate-100 flex flex-wrap items-center justify-between gap-2">
                <button
                  onClick={() => setViewingGroup(g)}
                  className="text-xs font-semibold text-slate-600 hover:text-indigo-600"
                >
                  View Members ({g.member_count})
                </button>
                <div className="flex items-center gap-2">
                  {g.is_member && (
                    <button
                      onClick={() => setEditingGroup({ ...g })}
                      className="inline-flex items-center gap-1 px-3 py-1.5 rounded-xl border border-slate-200 text-xs font-semibold text-slate-700 hover:bg-slate-50"
                    >
                      <Edit3 className="w-3.5 h-3.5" /> Edit
                    </button>
                  )}
                  {g.is_member ? (
                    <button
                      onClick={() => handleLeave(g.id)}
                      className="inline-flex items-center gap-1 px-3 py-1.5 rounded-xl bg-rose-50 text-rose-700 text-xs font-semibold hover:bg-rose-100"
                    >
                      <LogOut className="w-3.5 h-3.5" /> Leave
                    </button>
                  ) : (
                    <button
                      onClick={() => handleJoin(g.id)}
                      disabled={g.member_count >= g.max_members}
                      className="inline-flex items-center gap-1 px-3.5 py-1.5 rounded-xl bg-indigo-600 text-white text-xs font-semibold hover:bg-indigo-700 disabled:opacity-50"
                    >
                      <UserPlus className="w-3.5 h-3.5" />
                      {g.member_count >= g.max_members ? 'Full' : 'Join Group'}
                    </button>
                  )}
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Create Modal */}
      {showCreate && (
        <div className="fixed inset-0 z-50 bg-slate-900/50 flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl max-w-lg w-full p-6 shadow-xl space-y-4">
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-bold text-slate-900">Create Study Group</h2>
              <button onClick={() => setShowCreate(false)} className="text-slate-400 hover:text-slate-700">
                <X className="w-5 h-5" />
              </button>
            </div>
            <form onSubmit={handleCreate} className="space-y-3.5">
              <input
                type="text"
                required
                placeholder="Group Name"
                value={form.name}
                onChange={(e) => setForm({ ...form, name: e.target.value })}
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
                <input
                  type="number"
                  min={2}
                  max={20}
                  value={form.max_members}
                  onChange={(e) => setForm({ ...form, max_members: Number(e.target.value) })}
                  className="w-full px-3.5 py-2.5 rounded-xl border border-slate-200 text-sm"
                />
              </div>
              <input
                type="text"
                placeholder="Learning Goal"
                value={form.learning_goal}
                onChange={(e) => setForm({ ...form, learning_goal: e.target.value })}
                className="w-full px-3.5 py-2.5 rounded-xl border border-slate-200 text-sm"
              />
              <textarea
                rows={3}
                placeholder="Group Description"
                value={form.description}
                onChange={(e) => setForm({ ...form, description: e.target.value })}
                className="w-full px-3.5 py-2.5 rounded-xl border border-slate-200 text-sm"
              />
              <div className="flex justify-end gap-2 pt-2">
                <button
                  type="button"
                  onClick={() => setShowCreate(false)}
                  className="px-4 py-2 rounded-xl text-sm font-semibold text-slate-600 hover:bg-slate-100"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-5 py-2 rounded-xl bg-indigo-600 text-white text-sm font-semibold hover:bg-indigo-700"
                >
                  Create Group
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Edit Modal */}
      {editingGroup && (
        <div className="fixed inset-0 z-50 bg-slate-900/50 flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl max-w-lg w-full p-6 shadow-xl space-y-4">
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-bold text-slate-900">Edit Study Group</h2>
              <button onClick={() => setEditingGroup(null)} className="text-slate-400 hover:text-slate-700">
                <X className="w-5 h-5" />
              </button>
            </div>
            <form onSubmit={handleUpdate} className="space-y-3.5">
              <input
                type="text"
                required
                value={editingGroup.name}
                onChange={(e) => setEditingGroup({ ...editingGroup, name: e.target.value })}
                className="w-full px-3.5 py-2.5 rounded-xl border border-slate-200 text-sm"
              />
              <input
                type="text"
                value={editingGroup.learning_goal}
                onChange={(e) => setEditingGroup({ ...editingGroup, learning_goal: e.target.value })}
                className="w-full px-3.5 py-2.5 rounded-xl border border-slate-200 text-sm"
              />
              <div>
                <label className="block text-xs font-semibold text-slate-600 mb-1">
                  Progress: {editingGroup.progress_percent}%
                </label>
                <input
                  type="range"
                  min={0}
                  max={100}
                  value={editingGroup.progress_percent}
                  onChange={(e) =>
                    setEditingGroup({ ...editingGroup, progress_percent: Number(e.target.value) })
                  }
                  className="w-full"
                />
              </div>
              <div className="flex justify-end gap-2 pt-2">
                <button
                  type="button"
                  onClick={() => setEditingGroup(null)}
                  className="px-4 py-2 rounded-xl text-sm font-semibold text-slate-600 hover:bg-slate-100"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-5 py-2 rounded-xl bg-indigo-600 text-white text-sm font-semibold hover:bg-indigo-700"
                >
                  Save Changes
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Members Modal */}
      {viewingGroup && (
        <div className="fixed inset-0 z-50 bg-slate-900/50 flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl max-w-md w-full p-6 shadow-xl space-y-4">
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-bold text-slate-900">{viewingGroup.name} — Members</h2>
              <button onClick={() => setViewingGroup(null)} className="text-slate-400 hover:text-slate-700">
                <X className="w-5 h-5" />
              </button>
            </div>
            <div className="space-y-2.5 max-h-80 overflow-y-auto">
              {viewingGroup.members.map((m) => (
                <div key={m.user_id} className="p-3 rounded-xl bg-slate-50 border border-slate-100 flex items-center justify-between">
                  <div>
                    <p className="text-sm font-semibold text-slate-900">{m.full_name}</p>
                    <p className="text-xs text-slate-500">{m.college || m.email} • {m.skill_level}</p>
                  </div>
                  <span className="text-[11px] font-semibold uppercase px-2 py-0.5 rounded bg-indigo-50 text-indigo-700">
                    {m.role}
                  </span>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
