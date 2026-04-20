# Driftly 🚀

Driftly is a full-stack predictive engagement analytics platform. It tracks user behavior, feature adoption, and retention metrics, automatically calculating "drift scores" to identify at-risk users before they churn.

## ✨ Key Features

*   **Risk Monitor**: Automatically categorizes users into Active, Declining, or At-Risk tiers based on engagement drift compared to their historical baselines.
*   **Feature Adoption**: Tracks usage metrics across different application features to see what drives value via dynamic radar and trend charts.
*   **Cohort Analysis**: Visualizes weekly retention rates.
*   **Detailed User Profiles**: Deep dive into individual user journeys, session lengths, and raw event feeds.
*   **Gorgeous Dark UI**: Beautiful, responsive, and animated dashboard built with modern glassmorphism principles and Recharts.

## 🛠️ Tech Stack

*   **Frontend**: React (Vite), React Router, Recharts.
*   **Backend**: Python, FastAPI, SQLAlchemy (ORM).
*   **Database**: PostgreSQL.

---

## 🚀 Getting Started

Follow these steps to get Driftly running on your local machine.

### Prerequisites

*   Python 3.8+
*   Node.js 16+
*   PostgreSQL running locally (default fallback port: `5433` or `5432`)

### 1. Backend Setup

Open a terminal and navigate to the `backend` directory:

```bash
cd backend
```

Create a virtual environment (recommended) and install the Python dependencies:

```bash
python -m venv venv

# On Windows:
.\venv\Scripts\activate
# On macOS/Linux:
# source venv/bin/activate

pip install -r requirements.txt
```

**Configure the Database:**

1.  Review the `backend/.env` file. Ensure `DATABASE_URL` matches your local PostgreSQL credentials and port.
2.  Create the database natively using the provided script:
    ```bash
    python create_db.py
    ```
3.  Seed the database with realistic synthetic data (generates 6 weeks of metrics for 120 users):
    ```bash
    python seed_db.py
    ```

**Start the API Server:**

```bash
uvicorn main:app --reload
```
*The backend API will be running at `http://127.0.0.1:8000`.*

### 2. Frontend Setup

Open a **new** terminal and navigate to the `frontend` directory:

```bash
cd frontend
```

Install the Node dependencies:

```bash
npm install
```

**Start the Development Server:**

```bash
npm run dev
```
*The frontend interface will be running at `http://localhost:5173`.*

---

## 🤝 Contributing

Contributions are welcome! If you'd like to improve Driftly, please:
1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 🆘 Support

If you encounter any issues with setup or have questions, please open an issue on the GitHub repository.
