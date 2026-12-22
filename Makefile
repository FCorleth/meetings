.PHONY: build up down makemigrations migrate test lint typecheck check

build:
	docker compose up -d --build
up:
	docker compose up -d

down:
	docker compose down

makemigrations:
	docker compose exec api alembic revision --autogenerate -m "$(m)"

migrate:
	docker compose exec api alembic upgrade head

test:
	docker compose exec api pytest -v

lint:
	docker compose exec api ruff check .

typecheck:
	docker compose exec api mypy app

check: lint typecheck test

