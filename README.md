<div align="center">

# 🌊 Driftly

**See user drop-off before it happens.**

[![Build Status](https://img.shields.io/badge/build-passing-success?style=for-the-badge)](https://github.com/sarthakviche/Engagement-Drift-Analyzer-for-SaaS-Products)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg?style=for-the-badge)](https://opensource.org/licenses/MIT)
[![Version](https://img.shields.io/badge/version-v2.0.0-blueviolet?style=for-the-badge)](https://github.com/sarthakviche/Engagement-Drift-Analyzer-for-SaaS-Products/releases)

---

![Hero Image Placeholder](https://via.placeholder.com/1200x600.png?text=Driftly+Dashboard+Preview)

*Placeholder for Driftly UI demonstration GIF or screenshot.*

</div>

> **Driftly** is a production-ready behavioral analytics platform designed for modern SaaS products. It tracks user engagement trends, detects subtle engagement drift before churn occurs, and analyzes feature adoption rates using a high-performance, purely SQL-based analytics engine.

---

## ✨ Features

- 🚨 **Risk Monitor:** Automatically flags users as `Active`, `Declining`, or `At-Risk` using a custom drift scoring algorithm based on a 4-week historical baseline.
- 📈 **Feature Adoption Tracking:** Evaluates which modules of your SaaS product are driving engagement and which are being abandoned.
- 📥 **Drag-and-Drop Ingestion Pipeline:** Easily ingest historical user data via `sessions` and `events` CSV uploads straight from the dashboard.
- 🎨 **Bento-Grid Dashboard:** A stunning, highly responsive Next.js frontend built with TailwindCSS for a premium user experience.

---

## 🗄️ Database Architecture & Normalization

As a core focus of this project, the database has been meticulously designed and normalized to **Third Normal Form (3NF)** to ensure data integrity, eliminate redundancy, and support high-volume, multi-tenant analytical queries.

### 1. Relational Schema & 3NF Design
The database separates concerns into distinct entities, strictly adhering to normalization principles:
- **Organizations (`organizations`)**: The root entity for B2B multi-tenancy.
- **Users (`users` / `auth_users`)**: Decouples application usage tracking (`users`) from authentication credentials (`auth_users`), preventing bloated auth tables.
- **Sessions (`sessions`)**: Tracks contiguous periods of user activity.
- **Events (`events`)**: High-cardinality atomic actions (clicks, page views) referencing specific `sessions`.

By normalizing, we ensure that updates to an organization's metadata or a user's profile don't require scanning through millions of event rows.

### 2. Multi-Tenancy & Referential Integrity
- Every critical table (`users`, `sessions`, `events`) inherently carries an `org_id` foreign key.
- Strict `ON DELETE CASCADE` constraints are applied. If an organization or user is deleted, all orphan records (sessions, events, metrics) are purged automatically at the database level without requiring slow application-level loops.

### 3. Advanced Indexing Strategies
To support the real-time analytical dashboards over potentially millions of rows, compound and single-column B-Tree indexes were implemented:
- `idx_events_user`, `idx_events_time`: For rapid time-series filtering on events.
- `ix_events_user_timestamp`: A composite index specifically targeting the most common query pattern (filtering user actions within specific date ranges).
- `ix_sessions_org_time`: For fast aggregation of organization-wide dashboard metrics.

### 4. Pure SQL Analytics Engine
Rather than loading millions of rows into Python memory (which is slow and memory-intensive), Driftly relies on the database engine to do the heavy lifting:
- **Common Table Expressions (CTEs):** Used extensively to break down complex engagement calculations (e.g., aggregating weekly sessions, joining with event counts, and normalizing the scores).
- **Window Functions:** Employed for baseline generation and detecting standard deviations over 4-week rolling periods to calculate the "Engagement Drift Score".
- **JSONB Metadata:** The `events` table leverages PostgreSQL's binary JSON type (`JSONB`) to store arbitrary event properties without breaking the strict relational schema.

---

## 💻 Tech Stack

### Frontend
![Next.js](https://img.shields.io/badge/Next.js-000000?style=for-the-badge&logo=nextdotjs&logoColor=white)
![React](https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)
![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-38B2AC?style=for-the-badge&logo=tailwind-css&logoColor=white)
![TypeScript](https://img.shields.io/badge/TypeScript-007ACC?style=for-the-badge&logo=typescript&logoColor=white)

### Backend
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-316192?style=for-the-badge&logo=postgresql&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-D71F00?style=for-the-badge&logo=sqlalchemy&logoColor=white)

### Infrastructure
![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)

---

## 🚀 Getting Started

Driftly is fully containerized, making setup a breeze.

### Prerequisites
- [Docker](https://docs.docker.com/get-docker/) & Docker Compose
- Git

### Installation

**1. Clone the repository**
```bash
git clone https://github.com/sarthakviche/Engagement-Drift-Analyzer-for-SaaS-Products.git
cd Engagement-Drift-Analyzer-for-SaaS-Products
```

**2. Spin up the containers**
```bash
docker compose up --build
```
*Note: On initial boot, the backend automatically seeds the database with a demo organization and fake data.*

**3. Access the platform**
- **Dashboard:** [http://localhost:3000](http://localhost:3000)
- **API Docs:** [http://localhost:8000/docs](http://localhost:8000/docs)

> **Demo Credentials:** 
> - **Email:** `admin@driftly.com`
> - **Password:** `password123`

---

## 📁 Project Structure

```text
Engagement-Drift-Analyzer-for-SaaS-Products/
│
├── backend/                  # FastAPI Application
│   ├── alembic/              # Database migration scripts
│   ├── app/                  
│   │   ├── api/              # Route handlers (auth, ingestion, analytics)
│   │   ├── models/           # SQLAlchemy ORM models (Strictly Normalized)
│   │   ├── schemas/          # Pydantic validation schemas
│   │   └── services/         # Core business logic & SQL analytics engine
│   ├── seed.py               # Auto-populates initial demo data
│   └── Dockerfile            
│
├── frontend/                 # Next.js Frontend
│   ├── src/
│   │   ├── app/              # Next.js App Router pages (Dashboard, Ingest, etc.)
│   │   ├── components/       # Reusable React components (RiskBadge, RunJobsButton)
│   │   └── lib/              # API clients and utilities
│   ├── tailwind.config.js    # Design system configuration
│   └── Dockerfile            
│
├── docker-compose.yml        # Orchestrates Postgres, Backend, and Frontend
└── README.md                 
```

---

## 📊 Data Ingestion Details

You can bulk ingest historical data into the system via CSV from the **Data Ingestion** page.

| CSV Type | Required Header | Description |
| :--- | :--- | :--- |
| **Sessions** | `start_time` | Logs user session durations and intervals. |
| **Events** | `event_type` | Logs granular interactions like `page_view` or `button_click`. |

*(If an uploaded CSV references a user that doesn't exist, Driftly will automatically create the user profile on the fly).*

---

## 🤝 Contributing

We welcome contributions from the community! Whether you want to improve the SQL analytics engine, add new UI components, or fix bugs, your help is appreciated. 

1. Fork the project
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

<div align="center">
  <p>Built with ❤️ by the open-source community.</p>
</div>
