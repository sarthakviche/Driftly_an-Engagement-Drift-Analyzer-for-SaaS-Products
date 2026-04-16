# Engagement Drift Analyzer

A production-ready system that detects gradual user disengagement (engagement drift) using structured SQL-based analytics — no ML required.

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                        Client Browser                           │
│                    Next.js Frontend (:3000)                     │
└───────────────────────────┬─────────────────────────────────────┘
                            │ HTTP/REST
┌───────────────────────────▼─────────────────────────────────────┐
│                   FastAPI Backend (:8000)                        │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐  │
│  │  Ingestion   │  │  Analytics   │  │   Drift Detection    │  │
│  │  API Routes  │  │  API Routes  │  │   (SQL + CTEs)       │  │
│  └──────────────┘  └──────────────┘  └──────────────────────┘  │
│             │               │                   │               │
│  ┌──────────▼───────────────▼───────────────────▼───────────┐  │
│  │              SQLAlchemy ORM + Alembic Migrations          │  │
│  └──────────────────────────┬──────────────────────────────┘   │
└──────────────────────────────┼──────────────────────────────────┘
                               │
┌──────────────────────────────▼──────────────────────────────────┐
│                     PostgreSQL (:5432)                           │
│  users │ sessions │ events │ engagement_metrics │ retention_status│
└─────────────────────────────────────────────────────────────────┘
```

## Database Schema

```sql
users              → id, created_at
sessions           → id, user_id, session_start, session_end, duration
events             → id, user_id, event_type, timestamp
engagement_metrics → id, user_id, time_window, session_count, avg_session_duration, event_count, computed_at
retention_status   → user_id, risk_level, drift_score, last_updated
```

## Drift Detection Logic (Pure SQL)

Uses SQL window functions and CTEs to compare current vs historical baselines:

- **Active**: < 30% drop in engagement
- **Declining**: 30–60% drop in session frequency or event count
- **At-Risk**: > 60% drop in session frequency or event count

---

## Quick Start

### Prerequisites
- Docker & Docker Compose
- OR: Python 3.11+, Node.js 18+, PostgreSQL 14+

### Option 1: Docker (Recommended)

```bash
# Clone and start
cp .env.example .env
docker-compose up --build
```

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

### Option 2: Local Development

```bash
# Run the setup script
make setup      # Create venv, install deps, run migrations, seed data
make dev        # Start backend + frontend
```

Or step by step:

```bash
# Backend
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
alembic upgrade head
python seed.py
uvicorn app.main:app --reload --port 8000

# Frontend (new terminal)
cd frontend
npm install
npm run dev
```

---

## API Documentation

### Ingestion

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/users` | Create a user |
| POST | `/sessions` | Record a session |
| POST | `/events` | Record an event |
| POST | `/ingest/csv` | Bulk upload via CSV |

### Analytics

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/users/{id}/metrics` | Engagement metrics over time |
| GET | `/users/{id}/status` | Risk classification + drift score |
| GET | `/at-risk-users` | All Declining + At-Risk users |
| GET | `/dashboard-summary` | Aggregate counts for dashboard |

### Jobs

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/jobs/compute-metrics` | Recompute engagement metrics |
| POST | `/jobs/update-retention` | Recompute retention status |
| GET | `/export/at-risk-csv` | Download at-risk users as CSV |

---

## Example SQL Queries

### Compute weekly session count per user
```sql
SELECT
    user_id,
    DATE_TRUNC('week', session_start) AS week,
    COUNT(*) AS session_count,
    AVG(duration) AS avg_duration
FROM sessions
GROUP BY user_id, DATE_TRUNC('week', session_start);
```

### Drift detection using window functions
```sql
WITH weekly_sessions AS (
    SELECT user_id,
           DATE_TRUNC('week', session_start) AS week,
           COUNT(*) AS cnt
    FROM sessions
    GROUP BY user_id, week
),
ranked AS (
    SELECT *,
           ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY week DESC) AS rn
    FROM weekly_sessions
)
SELECT
    current.user_id,
    current.cnt AS current_week,
    baseline.cnt AS prev_week,
    ROUND((1.0 - current.cnt::numeric / NULLIF(baseline.cnt, 0)) * 100, 2) AS pct_drop
FROM ranked current
JOIN ranked baseline ON current.user_id = baseline.user_id
WHERE current.rn = 1 AND baseline.rn = 2;
```

---

## Project Structure

```
engagement-drift-analyzer/
├── backend/
│   ├── app/
│   │   ├── api/          # FastAPI routers
│   │   ├── models/       # SQLAlchemy ORM models
│   │   ├── schemas/      # Pydantic schemas
│   │   ├── services/     # Business logic
│   │   └── main.py
│   ├── alembic/          # Database migrations
│   ├── tests/            # pytest test suite
│   ├── seed.py           # Sample data generator
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── app/          # Next.js 14 App Router
│   │   ├── components/   # Reusable UI components
│   │   └── lib/          # API client utilities
│   ├── package.json
│   └── tailwind.config.js
├── docker-compose.yml
├── Makefile
└── .env.example
```
