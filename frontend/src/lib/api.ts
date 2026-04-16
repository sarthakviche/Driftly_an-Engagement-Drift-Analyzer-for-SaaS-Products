/**
 * src/lib/api.ts
 * ──────────────
 * Typed API client. All fetch calls go through this module.
 * Centralizes base URL, error handling, and type definitions.
 */

const BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

async function apiFetch<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE_URL}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...init,
  });
  if (!res.ok) {
    const body = await res.text();
    throw new Error(`API ${res.status}: ${body}`);
  }
  return res.json() as Promise<T>;
}

// ── Types ─────────────────────────────────────────────────────────────────────

export interface DashboardSummary {
  total_users: number;
  active_users: number;
  declining_users: number;
  at_risk_users: number;
  drift_rate_pct: number;
}

export interface AtRiskUser {
  user_id: number;
  risk_level: "Declining" | "At-Risk";
  drift_score: number;
  last_activity: string | null;
  session_count_last_week: number;
  event_count_last_week: number;
}

export interface EngagementMetric {
  id: number;
  user_id: number;
  time_window: string;
  window_start: string;
  session_count: number;
  avg_session_duration: number;
  event_count: number;
  computed_at: string;
}

export interface RetentionStatus {
  user_id: number;
  risk_level: "Active" | "Declining" | "At-Risk";
  drift_score: number;
  last_updated: string;
}

export interface UserStatus {
  user_id: number;
  status: RetentionStatus | null;
  recent_session_count: number;
  recent_event_count: number;
}

export interface UserMetrics {
  user_id: number;
  metrics: EngagementMetric[];
}

export interface JobResult {
  message: string;
  metrics_rows?: number;
  retention_rows?: number;
}

export interface IngestCSVResult {
  sessions_added: number;
  events_added: number;
  errors: string[];
}

// ── API functions ─────────────────────────────────────────────────────────────

export const api = {
  getDashboardSummary: () =>
    apiFetch<DashboardSummary>("/dashboard-summary"),

  getAtRiskUsers: () =>
    apiFetch<AtRiskUser[]>("/at-risk-users"),

  getUserStatus: (userId: number) =>
    apiFetch<UserStatus>(`/users/${userId}/status`),

  getUserMetrics: (userId: number) =>
    apiFetch<UserMetrics>(`/users/${userId}/metrics`),

  runAllJobs: () =>
    apiFetch<JobResult>("/jobs/run-all", { method: "POST" }),

  ingestCSV: async (file: File): Promise<IngestCSVResult> => {
    const formData = new FormData();
    formData.append("file", file);
    const res = await fetch(`${BASE_URL}/ingest/csv`, {
      method: "POST",
      body: formData,
    });
    if (!res.ok) {
      const body = await res.text();
      throw new Error(`CSV upload failed (${res.status}): ${body}`);
    }
    return res.json();
  },

  exportAtRiskCSV: () => `${BASE_URL}/export/at-risk-csv`,
};
