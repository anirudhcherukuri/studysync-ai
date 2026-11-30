import React, { useEffect, useState } from 'react';
import { Check, ShieldBan, UserCheck, X } from 'lucide-react';
import { useAuth } from '../hooks/useAuth';
import { collaborationsApi, extractErrorMessage } from '../services/api';
import type { CollaborationRequest } from '../types';

export const CollaborationsPage: React.FC = () => {
  const { user } = useAuth();
  const [requests, setRequests] = useState<CollaborationRequest[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const loadRequests = async () => {
    setLoading(true);
    try {
      const data = await collaborationsApi.list();
      setRequests(data);
    } catch (err) {
      setError(extractErrorMessage(err, 'Failed to load collaboration requests'));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadRequests();
  }, []);

  const handleRespond = async (id: number, status: 'accepted' | 'rejected' | 'blocked') => {
    try {
      await collaborationsApi.respond(id, status);
      loadRequests();
    } catch (err) {
      setError(extractErrorMessage(err, 'Failed to update request'));
    }
  };

  const incomingPending = requests.filter(
    (r) => r.receiver_id === user?.id && r.status === 'pending'
  );
  const outgoingPending = requests.filter(
    (r) => r.sender_id === user?.id && r.status === 'pending'
  );
  const accepted = requests.filter((r) => r.status === 'accepted');

  if (loading) {
    return <div className="h-64 bg-slate-200 rounded-2xl animate-pulse" />;
  }

  return (
    <div className="space-y-6">
      <div className="bg-white p-6 rounded-2xl border border-slate-200/80 shadow-sm">
        <h1 className="text-2xl font-bold text-slate-900">Collaboration Requests & Connections</h1>
        <p className="text-sm text-slate-500 mt-1">
          Manage incoming study partner requests and view your active peer network
        </p>
      </div>

      {error && (
        <div className="p-4 rounded-xl bg-rose-50 border border-rose-200 text-rose-700 text-sm">
          {error}
        </div>
      )}

      {/* Incoming Pending */}
      <div className="bg-white p-6 rounded-2xl border border-slate-200/80 shadow-sm space-y-4">
        <h2 className="text-base font-bold text-slate-900">
          Incoming Requests ({incomingPending.length})
        </h2>
        {incomingPending.length === 0 ? (
          <p className="text-sm text-slate-500">No pending incoming requests.</p>
        ) : (
          <div className="grid md:grid-cols-2 gap-4">
            {incomingPending.map((r) => (
              <div key={r.id} className="p-4 rounded-xl bg-slate-50 border border-slate-200 space-y-3">
                <div className="flex items-start justify-between">
                  <div>
                    <h3 className="text-sm font-bold text-slate-900">{r.sender.full_name}</h3>
                    <p className="text-xs text-slate-500">
                      {r.sender.college || 'Student'} • {r.sender.skill_level}
                    </p>
                  </div>
                  <span className="px-2.5 py-0.5 rounded-full bg-indigo-600 text-white text-xs font-bold">
                    {r.compatibility_score}% Match
                  </span>
                </div>
                <p className="text-xs text-slate-600 italic">"{r.message}"</p>
                <div className="flex flex-wrap gap-2 pt-1">
                  <button
                    onClick={() => handleRespond(r.id, 'accepted')}
                    className="inline-flex items-center gap-1 px-3.5 py-1.5 rounded-xl bg-emerald-600 text-white text-xs font-semibold hover:bg-emerald-700"
                  >
                    <Check className="w-3.5 h-3.5" /> Accept
                  </button>
                  <button
                    onClick={() => handleRespond(r.id, 'rejected')}
                    className="inline-flex items-center gap-1 px-3.5 py-1.5 rounded-xl bg-white border border-slate-200 text-slate-700 text-xs font-semibold hover:bg-slate-100"
                  >
                    <X className="w-3.5 h-3.5" /> Decline
                  </button>
                  <button
                    onClick={() => handleRespond(r.id, 'blocked')}
                    className="inline-flex items-center gap-1 px-3 py-1.5 rounded-xl text-rose-600 text-xs font-semibold hover:bg-rose-50"
                  >
                    <ShieldBan className="w-3.5 h-3.5" /> Block
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Accepted Connections */}
      <div className="bg-white p-6 rounded-2xl border border-slate-200/80 shadow-sm space-y-4">
        <h2 className="text-base font-bold text-slate-900 flex items-center gap-2">
          <UserCheck className="w-4 h-4 text-emerald-600" /> Accepted Study Connections ({accepted.length})
        </h2>
        {accepted.length === 0 ? (
          <p className="text-sm text-slate-500">No accepted connections yet. Explore Smart Matches!</p>
        ) : (
          <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
            {accepted.map((r) => {
              const peer = r.sender_id === user?.id ? r.receiver : r.sender;
              return (
                <div key={r.id} className="p-4 rounded-xl bg-emerald-50/40 border border-emerald-200/70 space-y-2">
                  <div className="flex items-center justify-between">
                    <h3 className="text-sm font-bold text-slate-900">{peer.full_name}</h3>
                    <span className="text-xs font-semibold text-emerald-700">
                      {r.compatibility_score}% Match
                    </span>
                  </div>
                  <p className="text-xs text-slate-600">{peer.college || peer.email}</p>
                  <div className="flex flex-wrap gap-1 pt-1">
                    {peer.subjects.slice(0, 3).map((s) => (
                      <span key={s} className="px-2 py-0.5 rounded bg-white text-[11px] text-slate-700 border border-slate-200">
                        {s}
                      </span>
                    ))}
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>

      {/* Sent Pending */}
      {outgoingPending.length > 0 && (
        <div className="bg-white p-6 rounded-2xl border border-slate-200/80 shadow-sm space-y-3">
          <h2 className="text-base font-bold text-slate-900">
            Sent Requests ({outgoingPending.length})
          </h2>
          <div className="grid sm:grid-cols-2 gap-3">
            {outgoingPending.map((r) => (
              <div key={r.id} className="p-3.5 rounded-xl bg-slate-50 border border-slate-200 flex items-center justify-between">
                <div>
                  <p className="text-sm font-semibold text-slate-900">{r.receiver.full_name}</p>
                  <p className="text-xs text-slate-500">{r.receiver.college}</p>
                </div>
                <span className="px-2.5 py-1 rounded-full bg-amber-50 text-amber-700 text-xs font-semibold">
                  Pending
                </span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};
