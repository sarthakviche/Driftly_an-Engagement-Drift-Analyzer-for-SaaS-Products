"use client";

import { useEffect, useState } from "react";
import { api, type DashboardSummary, type AtRiskUser } from "@/lib/api";
import { StatCard } from "@/components/StatCard";
import { RiskBadge } from "@/components/RiskBadge";
import { RunJobsButton } from "@/components/RunJobsButton";
import Link from "next/link";

export default function DashboardPage() {
  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [atRisk, setAtRisk] = useState<AtRiskUser[]>([]);
  const [loading, setLoading] = useState(true);

  const fetchData = async () => {
    try {
      const [s, users] = await Promise.all([
        api.getDashboardSummary(),
        api.getAtRiskUsers(),
      ]);
      setSummary(s);
      setAtRisk(users.slice(0, 5)); // Only show top 5 on dashboard
    } catch (err) {
      console.error("Failed to fetch dashboard data:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <div className="animate-pulse text-surface-400">Loading dashboard...</div>
      </div>
    );
  }

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-surface-900">Engagement Dashboard</h1>
          <p className="text-surface-500 mt-1">Real-time overview of user retention and behavioral drift.</p>
        </div>
        <RunJobsButton onComplete={fetchData} />
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <StatCard
          label="Total Users"
          value={summary?.total_users ?? 0}
          subtitle="All registered accounts"
        />
        <StatCard
          label="Active"
          variant="active"
          value={summary?.active_users ?? 0}
          subtitle="Stable engagement"
        />
        <StatCard
          label="Declining"
          variant="decline"
          value={summary?.declining_users ?? 0}
          subtitle="Showing signs of drift"
        />
        <StatCard
          label="At-Risk"
          variant="risk"
          value={summary?.at_risk_users ?? 0}
          subtitle="High churn probability"
        />
      </div>

      {/* Main Content Area */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* At-Risk Table Snippet */}
        <div className="lg:col-span-2 card overflow-hidden">
          <div className="px-6 py-4 border-b border-surface-100 flex items-center justify-between">
            <h2 className="font-semibold text-surface-900">Highest Risk Users</h2>
            <Link href="/at-risk" className="text-xs font-medium text-brand-600 hover:text-brand-700">
              View all
            </Link>
          </div>
          <div className="overflow-x-auto">
            <table className="data-table">
              <thead>
                <tr>
                  <th>User ID</th>
                  <th>Status</th>
                  <th>Drift Score</th>
                  <th>Last 7d Activity</th>
                </tr>
              </thead>
              <tbody>
                {atRisk.length === 0 ? (
                  <tr>
                    <td colSpan={4} className="text-center py-8 text-surface-400">
                      No at-risk users detected. Good job!
                    </td>
                  </tr>
                ) : (
                  atRisk.map((user) => (
                    <tr key={user.user_id}>
                      <td className="font-mono">
                        <Link href={`/users/${user.user_id}`} className="text-brand-600 hover:underline">
                          #{user.user_id}
                        </Link>
                      </td>
                      <td>
                        <RiskBadge level={user.risk_level} />
                      </td>
                      <td>
                        <span className="font-semibold text-surface-900">{user.drift_score}%</span>
                      </td>
                      <td className="text-surface-500">
                        {user.session_count_last_week} sessions, {user.event_count_last_week} events
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </div>

        {/* Drift Metrix Description */}
        <div className="card p-6 bg-brand-900 text-white border-none shadow-brand-200">
          <h3 className="font-semibold text-brand-100 uppercase tracking-wider text-xs">How it works</h3>
          <p className="mt-4 text-lg font-medium leading-relaxed">
            We measure <span className="text-brand-300">Drift</span> by comparing a user's current weekly activity 
            to their historical baseline.
          </p>
          <div className="mt-6 space-y-4">
            <div className="flex items-start gap-3">
              <div className="w-5 h-5 rounded-full bg-active/20 flex items-center justify-center text-[10px] text-active font-bold">1</div>
              <p className="text-sm text-brand-100/80 leading-snug">Aggregates sessions & events per window.</p>
            </div>
            <div className="flex items-start gap-3">
              <div className="w-5 h-5 rounded-full bg-decline/20 flex items-center justify-center text-[10px] text-decline font-bold">2</div>
              <p className="text-sm text-brand-100/80 leading-snug">Calculates percentage drop using SQL window functions.</p>
            </div>
            <div className="flex items-start gap-3">
              <div className="w-5 h-5 rounded-full bg-risk/20 flex items-center justify-center text-[10px] text-risk font-bold">3</div>
              <p className="text-sm text-brand-100/80 leading-snug">Classifies risk level based on configured thresholds.</p>
            </div>
          </div>
          <div className="mt-8 pt-6 border-t border-brand-800">
            <p className="text-xs text-brand-300/60 font-mono">DRIVE_RETENTION_THROUGH_DATA</p>
          </div>
        </div>
      </div>
    </div>
  );
}
