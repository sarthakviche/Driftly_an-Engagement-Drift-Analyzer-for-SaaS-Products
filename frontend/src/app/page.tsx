"use client";

import { useEffect, useState } from "react";
import { api, type DashboardSummary, type AtRiskUser } from "@/lib/api";
import Link from "next/link";
import { useRouter } from "next/navigation";

export default function DashboardPage() {
  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [loading, setLoading] = useState(true);
  const router = useRouter();

  const fetchData = async () => {
    try {
      const s = await api.getDashboardSummary();
      if (s.total_users === 0) {
        router.push("/ingest");
        return;
      }
      setSummary(s);
    } catch (err) {
      console.error("Failed to fetch dashboard data:", err);
      // If unauthorized, redirect
      if (err instanceof Error && err.message.includes("401")) {
        router.push("/login");
      }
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
    <div className="space-y-8 pt-6">
      {/* Top AppBar */}
      <header className="flex items-center justify-between bg-stone-50/80 backdrop-blur-xl shadow-sm shadow-stone-200/50 p-6 rounded-xl border border-outline-variant/10">
        <div className="flex items-center gap-4">
          <h1 className="text-xl font-extrabold text-stone-900 tracking-tight font-headline">Overview</h1>
        </div>
        <div className="flex gap-4">
          <button 
            onClick={() => api.runAllJobs().then(fetchData)}
            className="px-4 py-2 bg-neutral-900 text-white font-bold rounded-lg hover:bg-neutral-800 transition-colors flex items-center gap-2"
          >
            <span className="material-symbols-outlined text-sm">refresh</span>
            Refresh Data
          </button>
        </div>
      </header>

      {/* KPI Cards Grid */}
      <section className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {/* Total Users */}
        <div className="bg-surface-container-lowest rounded-xl p-6 shadow-sm shadow-stone-200/30 border-b-4 border-indigo-500/20">
          <div className="flex justify-between items-start mb-4">
            <div className="p-2 rounded-lg bg-indigo-500/10">
              <span className="material-symbols-outlined text-indigo-500">group</span>
            </div>
          </div>
          <div className="text-3xl font-black text-on-surface font-headline mb-1">{summary?.total_users ?? 0}</div>
          <div className="text-xs font-semibold text-on-surface-variant uppercase tracking-wide">Total Users</div>
        </div>

        {/* Active Users */}
        <div className="bg-surface-container-lowest rounded-xl p-6 shadow-sm shadow-stone-200/30 border-b-4 border-secondary/20">
          <div className="flex justify-between items-start mb-4">
            <div className="p-2 rounded-lg bg-secondary-container/10">
              <span className="material-symbols-outlined text-secondary">check_circle</span>
            </div>
          </div>
          <div className="text-3xl font-black text-on-surface font-headline mb-1">{summary?.active_users ?? 0}</div>
          <div className="text-xs font-semibold text-on-surface-variant uppercase tracking-wide">Active Users</div>
        </div>

        {/* Declining Users */}
        <div className="bg-surface-container-lowest rounded-xl p-6 shadow-sm shadow-stone-200/30 border-b-4 border-tertiary/20">
          <div className="flex justify-between items-start mb-4">
            <div className="p-2 rounded-lg bg-tertiary-container/10">
              <span className="material-symbols-outlined text-tertiary">trending_down</span>
            </div>
          </div>
          <div className="text-3xl font-black text-on-surface font-headline mb-1">{summary?.declining_users ?? 0}</div>
          <div className="text-xs font-semibold text-on-surface-variant uppercase tracking-wide">Declining Users</div>
        </div>

        {/* At-Risk Users */}
        <div className="bg-surface-container-lowest rounded-xl p-6 shadow-sm shadow-stone-200/30 border-b-4 border-error/20">
          <div className="flex justify-between items-start mb-4">
            <div className="p-2 rounded-lg bg-error-container/10">
              <span className="material-symbols-outlined text-error">warning</span>
            </div>
          </div>
          <div className="text-3xl font-black text-on-surface font-headline mb-1">{summary?.at_risk_users ?? 0}</div>
          <div className="text-xs font-semibold text-on-surface-variant uppercase tracking-wide">At-Risk Users</div>
        </div>
      </section>

      {/* Main Engagement Chart (Visual Placeholder) */}
      <section className="bg-surface-container-lowest rounded-xl p-8 shadow-sm shadow-stone-200/30">
        <div className="flex flex-col md:flex-row justify-between items-start md:items-center mb-10 gap-4">
          <div>
            <h3 className="text-xl font-bold text-on-surface font-headline">Engagement Trend</h3>
            <p className="text-sm text-on-surface-variant">Daily event totals over the last 14 days.</p>
          </div>
        </div>

        {/* Simplified Chart Area */}
        <div className="relative h-72 w-full bg-surface-container-low/30 rounded-xl flex items-end justify-between px-6 pb-1 overflow-hidden">
          <div className="absolute inset-0 flex flex-col justify-between py-10 opacity-10 pointer-events-none">
            <div className="border-t border-on-surface-variant w-full"></div>
            <div className="border-t border-on-surface-variant w-full"></div>
            <div className="border-t border-on-surface-variant w-full"></div>
          </div>
          
          {(summary?.engagement_trend || []).length === 0 ? (
            <div className="absolute inset-0 flex items-center justify-center text-sm text-on-surface-variant font-medium">
              No trend data available.
            </div>
          ) : (
            summary!.engagement_trend.map((point, i) => {
              // Very simple normalization for the bar height
              const maxEvents = Math.max(...summary!.engagement_trend.map(p => p.total_events), 1);
              const heightPct = Math.max(10, (point.total_events / maxEvents) * 100);
              return (
                <div key={i} className="w-12 bg-primary/20 rounded-t-lg relative group transition-all" style={{ height: `${heightPct}%` }}>
                  <div className="absolute inset-x-0 bottom-0 bg-primary rounded-t-lg transition-all group-hover:brightness-110 h-full"></div>
                  <div className="absolute -top-10 left-1/2 -translate-x-1/2 bg-neutral-900 text-white text-[10px] px-2 py-1 rounded opacity-0 group-hover:opacity-100 transition-opacity whitespace-nowrap z-10 pointer-events-none">
                    {point.total_events} events
                  </div>
                </div>
              );
            })
          )}
        </div>
      </section>
    </div>
  );
}
