"use client";

import { useEffect, useState } from "react";
import { api, type AtRiskUser } from "@/lib/api";
import { RiskBadge } from "@/components/RiskBadge";
import { format } from "date-fns";
import Link from "next/link";

export default function AtRiskPage() {
  const [users, setUsers] = useState<AtRiskUser[]>([]);
  const [loading, setLoading] = useState(true);

  const fetchData = async () => {
    try {
      const data = await api.getAtRiskUsers();
      setUsers(data);
    } catch (err) {
      console.error("Failed to fetch at-risk users:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-surface-900">At-Risk & Declining Users</h1>
          <p className="text-surface-500 mt-1">
            Detailed list of users showing significant drops in engagement.
          </p>
        </div>
        <div className="flex items-center gap-3">
          <a
            href={api.exportAtRiskCSV()}
            download
            className="btn-secondary"
          >
            <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4-4v12" />
            </svg>
            Export CSV
          </a>
        </div>
      </div>

      <div className="card overflow-hidden">
        <div className="overflow-x-auto">
          <table className="data-table">
            <thead>
              <tr>
                <th>User ID</th>
                <th>Risk Status</th>
                <th>Drift Score</th>
                <th>Last Activity</th>
                <th>Weekly Sessions</th>
                <th>Weekly Events</th>
              </tr>
            </thead>
            <tbody>
              {loading ? (
                 <tr>
                    <td colSpan={6} className="text-center py-12">
                      <div className="animate-pulse text-surface-400">Loading users...</div>
                    </td>
                 </tr>
              ) : users.length === 0 ? (
                <tr>
                  <td colSpan={6} className="text-center py-12 text-surface-400">
                    No users found in this category.
                  </td>
                </tr>
              ) : (
                users.map((user) => (
                  <tr key={user.user_id}>
                    <td className="font-mono font-medium">
                      <Link href={`/users/${user.user_id}`} className="text-brand-600 hover:underline">
                        #{user.user_id}
                      </Link>
                    </td>
                    <td>
                      <RiskBadge level={user.risk_level} />
                    </td>
                    <td>
                      <div className="flex items-center gap-2">
                        <span className="font-semibold text-surface-900">{user.drift_score}%</span>
                        <div className="w-16 h-1.5 bg-surface-100 rounded-full overflow-hidden">
                            <div 
                                className={`h-full ${user.risk_level === 'At-Risk' ? 'bg-risk' : 'bg-decline'}`}
                                style={{ width: `${user.drift_score}%` }}
                            />
                        </div>
                      </div>
                    </td>
                    <td className="text-surface-500">
                      {user.last_activity 
                        ? format(new Date(user.last_activity), "MMM d, yyyy · HH:mm")
                        : "Never"}
                    </td>
                    <td className="text-surface-700 font-medium">
                      {user.session_count_last_week}
                    </td>
                    <td className="text-surface-700 font-medium">
                      {user.event_count_last_week}
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
