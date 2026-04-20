# Engagement Drift Analyzer

Engagement Drift Analyzer is a full-stack app for ingesting user activity data, tracking engagement trends, and surfacing users who may be declining or at risk.

The project includes:
- A `FastAPI` backend with PostgreSQL, SQLAlchemy, and Alembic
- A `Next.js` frontend dashboard
- CSV ingestion for session and event data
- Docker and non-Docker setup options

## Project Structure

```text
.
├── backend/                # FastAPI backend
├── frontend/               # Next.js frontend
├── docker-compose.yml      # Local Docker stack
├── .env.example            # Example environment variables
├── sample_sessions.csv     # Sample session upload file
└── sample_events.csv       # Sample event upload file
```

## Prerequisites

### With Docker
- Docker
- Docker Compose

### Without Docker
- Python 3.11+
- Node.js 18+
- npm
- PostgreSQL 15+ running locally

## Environment Variables

Create a root `.env` file from `.env.example` and make sure these values are set:

```env
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres123
POSTGRES_DB=engagement_drift
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
DATABASE_URL=postgresql://postgres:postgres123@localhost:5432/engagement_drift
BACKEND_HOST=0.0.0.0
BACKEND_PORT=8000
SECRET_KEY=change-me-in-production-use-a-long-random-string
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## Setup With Docker

1. Clone the repository and move into the project folder.

```bash
git clone <your-repo-url>
cd Engagement-Drift-Analyzer
```

2. Create `.env` from `.env.example` and update the database password if needed.

3. Start the full stack:

```bash
docker compose up --build
```

4. Open the app:
- Frontend: `http://localhost:3000`
- Backend API docs: `http://localhost:8000/docs`
- Health check: `http://localhost:8000/health`

5. To stop the stack:

```bash
docker compose down
```

6. To stop and remove volumes too:

```bash
docker compose down -v
```

## Setup Without Docker

### 1. Create the database

Make sure PostgreSQL is running locally, then create:
- Database: `engagement_drift`
- User: `postgres`
- Password: `postgres123`

### 2. Configure environment variables

Create a root `.env` file with the values shown above.

### 3. Install backend dependencies

From the project root:

```bash
python -m venv backend/venv
```

Windows:

```bash
backend\venv\Scripts\activate
pip install -r requirements.txt
```

macOS/Linux:

```bash
source backend/venv/bin/activate
pip install -r requirements.txt
```

### 4. Run backend migrations

From the `backend` directory:

Windows:

```bash
cd backend
..\backend\venv\Scripts\alembic upgrade head
```

macOS/Linux:

```bash
cd backend
../backend/venv/bin/alembic upgrade head
```

### 5. Start the backend

From the `backend` directory:

Windows:

```bash
..\backend\venv\Scripts\uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

macOS/Linux:

```bash
../backend/venv/bin/uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

### 6. Install frontend dependencies

In a new terminal:

```bash
cd frontend
npm install
```

If needed, create `frontend/.env.local`:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### 7. Start the frontend

From the `frontend` directory:

```bash
npm run dev
```

Open:
- Frontend: `http://localhost:3000`
- Backend docs: `http://localhost:8000/docs`

## CSV Upload Notes

The ingestion endpoint is:

```text
POST /ingest/csv
```

Use the `X-Org-ID` header, for example:

```text
X-Org-ID: 1
```

Supported CSV formats:
- Session CSVs with `start_time` and `end_time`
- Session CSVs with `session_start` and `session_end`
- Event CSVs with `event_type` and `timestamp`

Sample files are included:
- `sample_sessions.csv`
- `sample_events.csv`

## Useful Commands

### Backend tests

```bash
cd backend
pytest
```

### Frontend lint

```bash
cd frontend
npm run lint
```

## Troubleshooting

- If the backend fails to connect to Postgres, recheck `DATABASE_URL` in the root `.env`.
- If uploads fail with database table errors, run Alembic migrations again.
- If the frontend cannot reach the backend, verify `NEXT_PUBLIC_API_URL=http://localhost:8000`.
- If Docker ports are busy, stop old processes or change the published ports in `docker-compose.yml`.
