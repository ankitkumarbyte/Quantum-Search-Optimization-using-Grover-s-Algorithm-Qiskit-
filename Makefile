.PHONY: up down build backend frontend test lint clean help

## ── Docker ───────────────────────────────────────────────────
up:          ## Start full stack (Docker)
	docker-compose up --build

down:        ## Stop all containers
	docker-compose down

build:       ## Build all Docker images
	docker-compose build

## ── Backend ──────────────────────────────────────────────────
backend:     ## Run backend locally (requires venv)
	cd backend && uvicorn main:app --reload --port 8000

backend-install: ## Install backend Python dependencies
	cd backend && pip install -r requirements.txt

test:        ## Run backend unit tests
	cd backend && pytest tests/ -v

## ── Frontend ─────────────────────────────────────────────────
frontend:    ## Run frontend dev server
	cd frontend && REACT_APP_API_URL=http://localhost:8000 npm start

frontend-install: ## Install frontend Node dependencies
	cd frontend && npm install

frontend-build:   ## Production build of frontend
	cd frontend && npm run build

## ── Code Quality ─────────────────────────────────────────────
lint:        ## Lint Python backend
	cd backend && python -m flake8 . --max-line-length=100 --exclude=venv,__pycache__

typecheck:   ## TypeScript type check frontend
	cd frontend && npx tsc --noEmit

## ── Utility ──────────────────────────────────────────────────
clean:       ## Remove build artifacts and caches
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .pytest_cache -exec rm -rf {} + 2>/dev/null || true
	rm -rf frontend/build frontend/node_modules/.cache

help:        ## Show this help message
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
	  awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'
