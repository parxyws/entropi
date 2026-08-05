DASHBOARD_APP ?= src/entropi/app/ui/dashboard/main.py

# ── App ────────────────────────────────────────────────────────────────────────
ui:
	uv run streamlit run $(DASHBOARD_APP)

api:
	uv run uvicorn entropi.app.api.main:app --reload

init-sqlite:
	> db/entropy.db

# ── Alembic migrations ─────────────────────────────────────────────────────────
migrate:
	uv run alembic upgrade head

migrate-down:
	uv run alembic downgrade -1

migrate-new:
	uv run alembic revision --autogenerate -m "$(name)"

migrate-history:
	uv run alembic history --verbose

migrate-current:
	uv run alembic current

stamp:
	uv run alembic stamp head

.PHONY: ui api init-sqlite migrate migrate-down migrate-new migrate-history migrate-current stamp