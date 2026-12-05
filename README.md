# budget-api

A backend budget API built with Flask: users can register, log in, and manage their own transactions.

## Setup

1. Clone the repo and cd into it: `git clone <repo-url> && cd budget-api`
2. Create and activate a virtualenv: `python -m venv .venv && source .venv/bin/activate`
3. Install dependencies: `pip install -r requirements.txt`
4. Copy `.env.example` to `.env` and fill in values
5. Run the app: `export FLASK_APP="budget_api:create_app" && flask run`

## Environment variables

These go in your `.env` file (copy from `.env.example`):

- `JWT_SECRET_KEY`: secret used to sign JWT tokens. Required in production; a dummy value is fine locally.
- `DATABASE_URL`: database connection string. Falls back to a local SQLite file in development/testing; must be set in production.

## Migrations

We use Flask-Migrate (Alembic):

1. Initialize once: `flask db init`
2. When models change, generate a migration: `flask db migrate -m "description"`
3. Apply migrations: `flask db upgrade`

## Run with Docker Compose

1. Copy `.env.example` to `.env` and set `JWT_SECRET_KEY` (and `DATABASE_URL` if not using the Compose db).
2. `docker compose up --build`
3. Verify: `curl -i http://localhost:8000/health` → `200 {"status":"ok"}`; then `POST /register`, `POST /login`, and `GET /transactions` with the Bearer token.

Data persists in the `pgdata` volume across `docker compose down` / `up`.

## Deploy to Render (live public URL)

This repo ships a [Render Blueprint](render.yaml). One click in the Render dashboard ("New Blueprint" → select this repo → apply) creates:

- a free **PostgreSQL** database (`budget-api-db`) whose connection string is injected as `DATABASE_URL`
- a free **web service** (`budget-api`) that builds the Dockerfile, runs `gunicorn -b 0.0.0.0:$PORT "budget_api:create_app('production')"`, and gets `JWT_SECRET_KEY` auto-generated

After it finishes, the live URL is `https://budget-api-<hash>.onrender.com` — verify with `curl -i https://<that-url>/health` (expect `200 {"status":"ok"}`), then register/login/create a transaction. Secrets (`JWT_SECRET_KEY`, `DATABASE_URL`) come only from environment variables set in the Render dashboard — never from the code.
