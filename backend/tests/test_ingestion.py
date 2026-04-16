"""
tests/test_ingestion.py
────────────────────────
Unit tests for the ingestion API endpoints.
"""

from datetime import datetime, timezone


# ── Users ─────────────────────────────────────────────────────────────────────

def test_create_user(client):
    resp = client.post("/users", json={})
    assert resp.status_code == 201
    data = resp.json()
    assert "id" in data
    assert "created_at" in data


def test_get_user_not_found(client):
    resp = client.get("/users/9999")
    assert resp.status_code == 404


def test_get_user(client):
    # Create then fetch
    user_id = client.post("/users", json={}).json()["id"]
    resp = client.get(f"/users/{user_id}")
    assert resp.status_code == 200
    assert resp.json()["id"] == user_id


# ── Sessions ──────────────────────────────────────────────────────────────────

def test_create_session(client):
    user_id = client.post("/users", json={}).json()["id"]
    payload = {
        "user_id": user_id,
        "session_start": "2024-01-10T10:00:00+00:00",
        "session_end": "2024-01-10T10:30:00+00:00",
    }
    resp = client.post("/sessions", json=payload)
    assert resp.status_code == 201
    data = resp.json()
    assert data["user_id"] == user_id
    # Duration should be auto-computed: 30 minutes = 1800 seconds
    assert data["duration"] == pytest.approx(1800.0)


def test_create_session_invalid_user(client):
    payload = {
        "user_id": 9999,
        "session_start": "2024-01-10T10:00:00+00:00",
    }
    resp = client.post("/sessions", json=payload)
    assert resp.status_code == 404


# ── Events ────────────────────────────────────────────────────────────────────

def test_create_event(client):
    user_id = client.post("/users", json={}).json()["id"]
    payload = {
        "user_id": user_id,
        "event_type": "page_view",
        "timestamp": "2024-01-10T10:05:00+00:00",
    }
    resp = client.post("/events", json=payload)
    assert resp.status_code == 201
    assert resp.json()["event_type"] == "page_view"


def test_create_event_invalid_user(client):
    payload = {
        "user_id": 9999,
        "event_type": "click",
        "timestamp": "2024-01-10T10:05:00+00:00",
    }
    resp = client.post("/events", json=payload)
    assert resp.status_code == 404


import pytest
