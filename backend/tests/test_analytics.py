"""
tests/test_analytics.py
────────────────────────
Tests for analytics computation and API endpoints.
Uses controlled data to verify drift classification logic.
"""

from datetime import datetime, timezone


def _create_user(client) -> int:
    return client.post("/users", json={}).json()["id"]


def _add_sessions(client, user_id: int, count: int, week_offset_days: int):
    """Add `count` sessions in a specific week (offset from now)."""
    for i in range(count):
        start = f"2024-01-{10 + week_offset_days:02d}T{10 + i}:00:00+00:00"
        end   = f"2024-01-{10 + week_offset_days:02d}T{10 + i}:30:00+00:00"
        client.post("/sessions", json={"user_id": user_id, "session_start": start, "session_end": end})


def _add_events(client, user_id: int, count: int, day: int):
    for i in range(count):
        client.post("/events", json={
            "user_id": user_id,
            "event_type": "page_view",
            "timestamp": f"2024-01-{day:02d}T10:{i:02d}:00+00:00",
        })


# ── Dashboard ─────────────────────────────────────────────────────────────────

def test_dashboard_summary_empty(client):
    """With no retention_status, dashboard should return zeros."""
    resp = client.get("/dashboard-summary")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_users"] == 0


def test_dashboard_summary_after_jobs(client):
    """After seeding + running jobs, dashboard should reflect user counts."""
    uid = _create_user(client)
    _add_sessions(client, uid, 5, 0)   # current week
    _add_sessions(client, uid, 5, -7)  # previous week
    _add_events(client, uid, 10, 10)

    # Run the computation jobs
    resp = client.post("/jobs/run-all")
    assert resp.status_code == 200
    j = resp.json()
    assert j["metrics_rows"] > 0
    assert j["retention_rows"] > 0

    # Dashboard should now show 1 user
    d = client.get("/dashboard-summary").json()
    assert d["total_users"] == 1


# ── At-Risk users ─────────────────────────────────────────────────────────────

def test_at_risk_users_empty(client):
    resp = client.get("/at-risk-users")
    assert resp.status_code == 200
    assert resp.json() == []


def test_user_metrics_not_found(client):
    resp = client.get("/users/9999/metrics")
    assert resp.status_code == 404


def test_user_status_not_found(client):
    resp = client.get("/users/9999/status")
    assert resp.status_code == 404


def test_user_metrics_empty_before_job(client):
    uid = _create_user(client)
    resp = client.get(f"/users/{uid}/metrics")
    assert resp.status_code == 200
    assert resp.json()["metrics"] == []


# ── Drift score direction ─────────────────────────────────────────────────────

def test_active_user_has_low_drift(client):
    """User with stable sessions should be Active."""
    uid = _create_user(client)
    # Equal sessions both weeks = 0% drop
    _add_sessions(client, uid, 5, 0)
    _add_sessions(client, uid, 5, -7)

    client.post("/jobs/run-all")
    status = client.get(f"/users/{uid}/status").json()
    assert status["status"]["risk_level"] == "Active"
    assert status["status"]["drift_score"] < 30


def test_health_endpoint(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"
