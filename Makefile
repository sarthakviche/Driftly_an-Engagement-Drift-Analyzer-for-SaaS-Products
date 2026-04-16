.PHONY: setup dev backend frontend migrate seed test clean

# ── Variables ────────────────────────────────────────────────────────────────
PYTHON      := python
VENV        := backend/venv
PIP         := $(VENV)/Scripts/pip  # Windows paths
UVICORN     := $(VENV)/Scripts/uvicorn
ALEMBIC     := $(VENV)/Scripts/alembic

# ── Bootstrap ────────────────────────────────────────────────────────────────
setup: ## Full one-time project setup (venv, deps, migrate, seed)
	@echo "==> Creating Python virtual environment..."
	$(PYTHON) -m venv $(VENV)
	@echo "==> Installing backend dependencies..."
	$(PIP) install -r backend/requirements.txt
	@echo "==> Running database migrations..."
	cd backend && ../$(ALEMBIC) upgrade head
	@echo "==> Seeding sample data..."
	cd backend && ../$(VENV)/Scripts/python seed.py
	@echo "==> Installing frontend dependencies..."
	cd frontend && npm install
	@echo ""
	@echo "✅  Setup complete. Run 'make dev' to start both servers."

# ── Dev Servers ──────────────────────────────────────────────────────────────
dev: ## Start backend + frontend concurrently
	@echo "==> Starting backend on :8000 and frontend on :3000 ..."
	start /B $(UVICORN) app.main:app --reload --port 8000 --app-dir backend
	cd frontend && npm run dev

backend: ## Start only the FastAPI backend
	cd backend && ../$(UVICORN) app.main:app --reload --port 8000

frontend: ## Start only the Next.js frontend
	cd frontend && npm run dev

# ── Database ─────────────────────────────────────────────────────────────────
migrate: ## Run Alembic migrations
	cd backend && ../$(ALEMBIC) upgrade head

seed: ## Seed sample data
	cd backend && ../$(VENV)/Scripts/python seed.py

# ── Testing ──────────────────────────────────────────────────────────────────
test: ## Run pytest suite
	cd backend && ../$(VENV)/Scripts/pytest tests/ -v

# ── Docker ───────────────────────────────────────────────────────────────────
docker-up: ## Start everything with Docker Compose
	docker-compose up --build

docker-down: ## Stop Docker Compose
	docker-compose down

docker-clean: ## Remove volumes and containers
	docker-compose down -v --remove-orphans

# ── Utilities ────────────────────────────────────────────────────────────────
clean: ## Remove venv and node_modules
	rm -rf backend/venv frontend/node_modules frontend/.next

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-20s\033[0m %s\n", $$1, $$2}'
