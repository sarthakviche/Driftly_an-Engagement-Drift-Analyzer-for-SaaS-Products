"use client";

import { useEffect, useState } from "react";
import { api, type UserStatus, type UserMetrics } from "@/lib/api";
import { RiskBadge } from "@/components/RiskBadge";
import { format } from "date-fns";
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  AreaChart,
  Area,
} from "recharts";

export default function UserDetailPage({ params }: { params: { id: string } }) {
  const userId = parseInt(params.id);
  const [status, setStatus] = useState<UserStatus | null>(null);
  const [metrics, setMetrics] = useState<UserMetrics | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [s, m] = await Promise.all([
          api.getUserStatus(userId),
          api.getUserMetrics(userId),
        ]);
        setStatus(s);
        setMetrics(m);
      } catch (err) {
        console.error("Failed to fetch user data:", err);
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, [userId]);

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <div className="animate-pulse text-surface-400">Loading user profile...</div>
      </div>
    );
  }

  if (!status) {
    return (
      <div className="card p-12 text-center">
        <p className="text-surface-500">User not found.</p>
      </div>
    );
  }

  const chartData = metrics?.metrics.map((m) => ({
    date: format(new Date(m.window_start), "MMM d"),
    sessions: m.session_count,
    events: m.event_count,
  })) || [];

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="flex items-end justify-between">
        <div>
          <h1 className="text-3xl font-bold text-surface-900 flex items-center gap-4">
            User #{userId}
            {status.status && <RiskBadge level={status.status.risk_level} />}
          </h1>
          <p className="text-surface-500 mt-1">
            Activity profile and engagement drift analysis.
          </p>
        </div>
        <div className="text-right">
            <p className="text-xs font-semibold text-surface-400 uppercase">Drift Score</p>
            <p className="text-4xl font-black text-surface-900">{status.status?.drift_score.toFixed(1) ?? "0.0"}%</p>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Left Col: Engagement Chart */}
        <div className="lg:col-span-2 space-y-8">
          <div className="card p-6">
            <h3 className="font-semibold text-surface-900 mb-6">Weekly Engagement Trend</h3>
            <div className="h-80 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={chartData}>
                  <defs>
                    <linearGradient id="colorSessions" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#6366f1" stopOpacity={0.1}/>
                      <stop offset="95%" stopColor="#6366f1" stopOpacity={0}/>
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f3f5" />
                  <XAxis 
                    dataKey="date" 
                    axisLine={false} 
                    tickLine={false} 
                    tick={{ fill: '#868e96', fontSize: 12 }}
                    dy={10}
                  />
                  <YAxis 
                    axisLine={false} 
                    tickLine={false} 
                    tick={{ fill: '#868e96', fontSize: 12 }}
                  />
                  <Tooltip 
                    contentStyle={{ borderRadius: '12px', border: 'none', boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)' }}
                  />
                  <Area 
                    type="monotone" 
                    dataKey="sessions" 
                    stroke="#6366f1" 
                    strokeWidth={3}
                    fillOpacity={1} 
                    fill="url(#colorSessions)" 
                  />
                </AreaChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="card overflow-hidden">
            <div className="px-6 py-4 border-b border-surface-100">
                <h3 className="font-semibold text-surface-900">Historical Metrics</h3>
            </div>
            <table className="data-table">
                <thead>
                    <tr>
                        <th>Window Start</th>
                        <th>Sessions</th>
                        <th>Avg. Duration</th>
                        <th>Event Count</th>
                    </tr>
                </thead>
                <tbody>
                    {metrics?.metrics.map((m) => (
                        <tr key={m.id}>
                            <td className="text-surface-500">{format(new Date(m.window_start), "MMM d, yyyy")}</td>
                            <td className="font-medium">{m.session_count}</td>
                            <td className="text-surface-500">{(m.avg_session_duration / 60).toFixed(1)}m</td>
                            <td className="font-medium">{m.event_count}</td>
                        </tr>
                    ))}
                </tbody>
            </table>
          </div>
        </div>

        {/* Right Col: Stats & Summary */}
        <div className="space-y-8">
            <div className="card p-6 border-l-4 border-l-brand-600">
                <h3 className="text-xs font-bold text-surface-400 uppercase tracking-widest">Profile Summary</h3>
                <div className="mt-6 space-y-6">
                    <div>
                        <p className="text-sm text-surface-500">Sessions (Last 7 Days)</p>
                        <p className="text-2xl font-bold text-surface-900">{status.recent_session_count}</p>
                    </div>
                    <div>
                        <p className="text-sm text-surface-500">Events (Last 7 Days)</p>
                        <p className="text-2xl font-bold text-surface-900">{status.recent_event_count}</p>
                    </div>
                    <div>
                        <p className="text-sm text-surface-500">Last Computation</p>
                        <p className="text-sm font-medium text-surface-900">
                            {status.status?.last_updated 
                                ? format(new Date(status.status.last_updated), "MMM d, HH:mm")
                                : "N/A"}
                        </p>
                    </div>
                </div>
            </div>

            <div className={`card p-6 bg-surface-900 text-white ${status.status?.risk_level === 'At-Risk' ? 'ring-2 ring-risk ring-offset-2 ring-offset-surface-50' : ''}`}>
                <h3 className="text-xs font-bold text-surface-400 uppercase tracking-widest">Intervention Guide</h3>
                <div className="mt-4 space-y-4">
                    {status.status?.risk_level === 'At-Risk' && (
                        <p className="text-sm leading-relaxed text-surface-300">
                            High priority! This user's engagement has dropped by over <span className="text-risk font-bold">60%</span>. 
                            Schedule a re-engagement email or check for recent support tickets.
                        </p>
                    )}
                    {status.status?.risk_level === 'Declining' && (
                        <p className="text-sm leading-relaxed text-surface-300">
                            Moderate risk. User is showing signs of disinterest. Consider sending a 
                            "What's new" newsletter or a feedback survey.
                        </p>
                    )}
                    {status.status?.risk_level === 'Active' && (
                        <p className="text-sm leading-relaxed text-surface-300">
                            User is healthy. Keep up the great work! No immediate action required.
                        </p>
                    )}
                </div>
            </div>
        </div>
      </div>
    </div>
  );
}
