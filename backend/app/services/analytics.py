"""
app/services/analytics.py
──────────────────────────
Core analytics engine using pure SQL with window functions and CTEs.

Key operations:
1. compute_engagement_metrics()  — aggregates sessions/events per time window
2. compute_retention_status()    — detects drift by comparing windows
3. get_dashboard_summary()       — aggregate counts for the dashboard
4. get_at_risk_users()           — filtered + sorted list for the AT-Risk table
"""

from __future__ import annotations

import logging
from datetime import datetime, timezone

from sqlalchemy import text
from sqlalchemy.orm import Session as DBSession

from app.config import settings
from app.models.engagement_metric import EngagementMetric
from app.models.retention_status import RetentionStatus

logger = logging.getLogger(__name__)


# ─────────────────────────────────────────────────────────────────────────────
# 1. Compute Engagement Metrics
# ─────────────────────────────────────────────────────────────────────────────

def compute_engagement_metrics(db: DBSession) -> int:
    """
    Aggregate sessions and events into the engagement_metrics table.
    Computes WEEKLY windows (the primary granularity for drift detection).
    Also computes DAILY windows for the trend chart.

    Strategy:
    - DELETE all existing rows (full recompute is cheaper than upsert for small datasets)
    - INSERT aggregated results from a single SQL query per window type

    Returns the number of rows inserted.
    """
    now = datetime.now(timezone.utc)

    # ── Clean existing computed metrics ────────────────────────────────────
    db.execute(text("DELETE FROM engagement_metrics"))

    # ── Weekly aggregation ─────────────────────────────────────────────────
    # DATE_TRUNC('week', ...) returns Monday 00:00:00 of the ISO week.
    weekly_sql = text("""
        INSERT INTO engagement_metrics
            (user_id, time_window, window_start, session_count, avg_session_duration,
             event_count, computed_at)
        WITH session_agg AS (
            SELECT
                user_id,
                DATE_TRUNC('week', session_start AT TIME ZONE 'UTC') AS window_start,
                COUNT(*)                     AS session_count,
                COALESCE(AVG(duration), 0)   AS avg_duration
            FROM sessions
            GROUP BY user_id, DATE_TRUNC('week', session_start AT TIME ZONE 'UTC')
        ),
        event_agg AS (
            SELECT
                user_id,
                DATE_TRUNC('week', timestamp AT TIME ZONE 'UTC') AS window_start,
                COUNT(*) AS event_count
            FROM events
            GROUP BY user_id, DATE_TRUNC('week', timestamp AT TIME ZONE 'UTC')
        ),
        all_users_windows AS (
            SELECT user_id, window_start FROM session_agg
            UNION
            SELECT user_id, window_start FROM event_agg
        )
        SELECT
            u.user_id,
            'weekly'              AS time_window,
            u.window_start,
            COALESCE(s.session_count, 0)    AS session_count,
            COALESCE(s.avg_duration, 0)     AS avg_session_duration,
            COALESCE(e.event_count, 0)      AS event_count,
            :now                            AS computed_at
        FROM all_users_windows u
        LEFT JOIN session_agg s
            ON s.user_id = u.user_id AND s.window_start = u.window_start
        LEFT JOIN event_agg e
            ON e.user_id = u.user_id AND e.window_start = u.window_start
        ORDER BY u.user_id, u.window_start
    """)

    result_weekly = db.execute(weekly_sql, {"now": now})

    # ── Daily aggregation ──────────────────────────────────────────────────
    daily_sql = text("""
        INSERT INTO engagement_metrics
            (user_id, time_window, window_start, session_count, avg_session_duration,
             event_count, computed_at)
        WITH session_agg AS (
            SELECT
                user_id,
                DATE_TRUNC('day', session_start AT TIME ZONE 'UTC') AS window_start,
                COUNT(*)                     AS session_count,
                COALESCE(AVG(duration), 0)   AS avg_duration
            FROM sessions
            GROUP BY user_id, DATE_TRUNC('day', session_start AT TIME ZONE 'UTC')
        ),
        event_agg AS (
            SELECT
                user_id,
                DATE_TRUNC('day', timestamp AT TIME ZONE 'UTC') AS window_start,
                COUNT(*) AS event_count
            FROM events
            GROUP BY user_id, DATE_TRUNC('day', timestamp AT TIME ZONE 'UTC')
        ),
        all_users_windows AS (
            SELECT user_id, window_start FROM session_agg
            UNION
            SELECT user_id, window_start FROM event_agg
        )
        SELECT
            u.user_id,
            'daily'               AS time_window,
            u.window_start,
            COALESCE(s.session_count, 0)    AS session_count,
            COALESCE(s.avg_duration, 0)     AS avg_session_duration,
            COALESCE(e.event_count, 0)      AS event_count,
            :now                            AS computed_at
        FROM all_users_windows u
        LEFT JOIN session_agg s
            ON s.user_id = u.user_id AND s.window_start = u.window_start
        LEFT JOIN event_agg e
            ON e.user_id = u.user_id AND e.window_start = u.window_start
        ORDER BY u.user_id, u.window_start
    """)

    result_daily = db.execute(daily_sql, {"now": now})
    db.commit()

    total = (result_weekly.rowcount or 0) + (result_daily.rowcount or 0)
    logger.info("compute_engagement_metrics: inserted %d rows", total)
    return total


# ─────────────────────────────────────────────────────────────────────────────
# 2. Compute Retention Status (Drift Detection)
# ─────────────────────────────────────────────────────────────────────────────

def compute_retention_status(db: DBSession) -> int:
    """
    Compare each user's MOST RECENT weekly window with their PREVIOUS weekly window.

    Drift is measured as the percentage drop in session_count.
    We blend session + event count drops (60/40 weighted) for a single drift_score.

    Classification:
        drift_score < declining_threshold  → Active
        declining_threshold ≤ drift_score < at_risk_threshold → Declining
        drift_score ≥ at_risk_threshold    → At-Risk

    Users with only one week of data are given drift_score = 0 (Active).
    Users with no activity at all are given drift_score = 100 (At-Risk).

    Returns the number of retention_status rows upserted.
    """
    now = datetime.now(timezone.utc)
    declining = settings.declining_threshold
    at_risk = settings.at_risk_threshold

    # ── Full-recompute approach (simpler, correct for our dataset size) ────
    db.execute(text("DELETE FROM retention_status"))

    drift_sql = text("""
        INSERT INTO retention_status (user_id, risk_level, drift_score, last_updated)
        WITH
        -- Only weekly metrics, ordered most-recent-first per user
        ranked_weekly AS (
            SELECT
                user_id,
                window_start,
                session_count,
                event_count,
                ROW_NUMBER() OVER (
                    PARTITION BY user_id
                    ORDER BY window_start DESC
                ) AS rn
            FROM engagement_metrics
            WHERE time_window = 'weekly'
        ),
        -- Current = most recent week, baseline = second most recent
        current_window AS (
            SELECT user_id, session_count, event_count FROM ranked_weekly WHERE rn = 1
        ),
        baseline_window AS (
            SELECT user_id, session_count, event_count FROM ranked_weekly WHERE rn = 2
        ),
        -- Users who have at least one week of metric data
        users_with_metrics AS (
            SELECT DISTINCT user_id FROM engagement_metrics WHERE time_window = 'weekly'
        ),
        -- All users in the system
        all_users AS (
            SELECT id AS user_id FROM users
        ),
        drift_calc AS (
            SELECT
                a.user_id,
                CASE
                    -- No metric data at all → fully at risk
                    WHEN uwm.user_id IS NULL THEN 100.0
                    -- Only one week of data → no drift detectable
                    WHEN b.user_id IS NULL THEN 0.0
                    -- Both weeks present → compute weighted drift
                    ELSE GREATEST(0.0,
                        0.6 * (1.0 - c.session_count::float / NULLIF(b.session_count, 0)) * 100
                        +
                        0.4 * (1.0 - c.event_count::float  / NULLIF(b.event_count,   0)) * 100
                    )
                END AS drift_score
            FROM all_users a
            LEFT JOIN users_with_metrics uwm ON uwm.user_id = a.user_id
            LEFT JOIN current_window c  ON c.user_id = a.user_id
            LEFT JOIN baseline_window b ON b.user_id = a.user_id
        )
        SELECT
            user_id,
            CASE
                WHEN drift_score >= :at_risk    THEN 'At-Risk'
                WHEN drift_score >= :declining  THEN 'Declining'
                ELSE                                 'Active'
            END AS risk_level,
            LEAST(drift_score, 100.0) AS drift_score,
            :now AS last_updated
        FROM drift_calc
    """)

    result = db.execute(drift_sql, {
        "at_risk": at_risk,
        "declining": declining,
        "now": now,
    })
    db.commit()

    count = result.rowcount or 0
    logger.info("compute_retention_status: upserted %d rows", count)
    return count


# ─────────────────────────────────────────────────────────────────────────────
# 3. Dashboard Summary
# ─────────────────────────────────────────────────────────────────────────────

def get_dashboard_summary(db: DBSession) -> dict:
    """Return aggregate counts for the dashboard header cards."""
    row = db.execute(text("""
        SELECT
            COUNT(*)                                                AS total_users,
            COUNT(*) FILTER (WHERE risk_level = 'Active')          AS active_users,
            COUNT(*) FILTER (WHERE risk_level = 'Declining')       AS declining_users,
            COUNT(*) FILTER (WHERE risk_level = 'At-Risk')         AS at_risk_users
        FROM retention_status
    """)).fetchone()

    if row is None or row.total_users == 0:
        return {
            "total_users": 0,
            "active_users": 0,
            "declining_users": 0,
            "at_risk_users": 0,
            "drift_rate_pct": 0.0,
        }

    total = row.total_users
    drifted = (row.declining_users or 0) + (row.at_risk_users or 0)
    drift_rate = round(drifted / total * 100, 1) if total > 0 else 0.0

    return {
        "total_users": total,
        "active_users": row.active_users or 0,
        "declining_users": row.declining_users or 0,
        "at_risk_users": row.at_risk_users or 0,
        "drift_rate_pct": drift_rate,
    }


# ─────────────────────────────────────────────────────────────────────────────
# 4. At-Risk Users List
# ─────────────────────────────────────────────────────────────────────────────

def get_at_risk_users(db: DBSession) -> list[dict]:
    """
    Return all Declining and At-Risk users with their last activity + recent stats.
    Sorted by drift_score descending (worst first).
    """
    rows = db.execute(text("""
        SELECT
            rs.user_id,
            rs.risk_level,
            rs.drift_score,
            rs.last_updated,
            -- Most recent session
            MAX(s.session_start) AS last_activity,
            -- Sessions in last 7 days
            COUNT(s.id) FILTER (
                WHERE s.session_start >= NOW() - INTERVAL '7 days'
            ) AS session_count_last_week,
            -- Events in last 7 days
            COUNT(e.id) FILTER (
                WHERE e.timestamp >= NOW() - INTERVAL '7 days'
            ) AS event_count_last_week
        FROM retention_status rs
        JOIN users u ON u.id = rs.user_id
        LEFT JOIN sessions s ON s.user_id = rs.user_id
        LEFT JOIN events e   ON e.user_id = rs.user_id
        WHERE rs.risk_level IN ('Declining', 'At-Risk')
        GROUP BY rs.user_id, rs.risk_level, rs.drift_score, rs.last_updated
        ORDER BY rs.drift_score DESC, rs.user_id
    """)).fetchall()

    return [
        {
            "user_id": r.user_id,
            "risk_level": r.risk_level,
            "drift_score": round(r.drift_score, 2),
            "last_activity": r.last_activity,
            "session_count_last_week": r.session_count_last_week or 0,
            "event_count_last_week": r.event_count_last_week or 0,
        }
        for r in rows
    ]


# ─────────────────────────────────────────────────────────────────────────────
# 5. Per-User Analytics
# ─────────────────────────────────────────────────────────────────────────────

def get_user_status(db: DBSession, user_id: int) -> dict:
    """Return the retention status + recent activity counts for one user."""
    status = db.execute(text("""
        SELECT user_id, risk_level, drift_score, last_updated
        FROM retention_status
        WHERE user_id = :uid
    """), {"uid": user_id}).fetchone()

    recent = db.execute(text("""
        SELECT
            COUNT(DISTINCT s.id) FILTER (WHERE s.session_start >= NOW() - INTERVAL '7 days') AS sessions_7d,
            COUNT(DISTINCT e.id) FILTER (WHERE e.timestamp    >= NOW() - INTERVAL '7 days') AS events_7d
        FROM users u
        LEFT JOIN sessions s ON s.user_id = u.id
        LEFT JOIN events   e ON e.user_id = u.id
        WHERE u.id = :uid
    """), {"uid": user_id}).fetchone()

    return {
        "user_id": user_id,
        "status": dict(status._mapping) if status else None,
        "recent_session_count": recent.sessions_7d or 0 if recent else 0,
        "recent_event_count": recent.events_7d or 0 if recent else 0,
    }
