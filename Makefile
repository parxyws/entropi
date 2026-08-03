DASHBOARD_APP ?= app/ui/dashboard/main.py

ui:
	PYTHONPATH=$(shell pwd) streamlit run ${DASHBOARD_APP}

api:
	PYTHONPATH=$(shell pwd) uvicorn app.api.main:app --reload

init-sqlite:
	> entropy.db

.PHONY: ui api init-sqlite