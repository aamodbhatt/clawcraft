SHELL := /bin/bash

.PHONY: install api web cli up down logs test fmt

install:
	cd apps/api && pip install -e .[dev]
	cd cli && pip install -e .
	cd apps/web && npm install

api:
	cd apps/api && uvicorn app.main:app --reload --port 8000

web:
	cd apps/web && npm run dev

cli:
	cd cli && pip install -e .

up:
	docker compose up -d --build

down:
	docker compose down

logs:
	docker compose logs -f

test:
	cd apps/api && pytest

fmt:
	cd apps/api && ruff check . --fix
