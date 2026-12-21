.PHONY: build up down makemigrations migrate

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