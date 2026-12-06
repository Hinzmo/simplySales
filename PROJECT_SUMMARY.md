# Project Summary

## Core Resource

**Company / Account**: Stores company details (`name`, `contact`, `revenue`) scoped to a specific salesperson via `owner_id`. Sales reps only see and manage their own client accounts, while admins can access all accounts.

## Current Models (`app/models.py`)

- **User**: `id`, `username`, `password_hash`, `created_at`, `role`.
- **Company**: `id`, `name`, `contact`, `revenue`, `owner_id` (foreign key referencing `users.id`).

## How Auth Works

- Stateless JWTs via `Authorization: Bearer <token>` headers.
- Token issuance: `POST /login` in `app/routes/auth.py` generates a 15-minute token with claims for `sub` (string user ID) and `role`.
- Route protection: The `@require_auth` decorator in `app/middleware/require_auth.py` decodes the Bearer token and assigns `g.current_user_id`.

## Where Files Live

- **App Factory & Configuration**: `app/__init__.py`, `app/config.py`, `app/extensions.py`
- **Models**: `app/models.py` (`User`, `Company`)
- **Auth & Middleware**: `app/routes/auth.py`, `app/middleware/require_auth.py`
- **API Routes**: `app/routes/__init__.py`, `app/routes/companies.py`
- **Migrations**: `migrations/`
- **Tests**: `tests/`
- **Project Pitch**: `docs/project_pitch.md`

## Endpoints

- `GET /`, `GET /ping` – basic health checks
- `POST /register`, `POST /login` – user registration and JWT login
- `GET /profile` – authenticated user profile
- `GET /admin/server-health` – admin-only health check
- `GET/POST /companies`, `GET/PATCH/DELETE /companies/<id>` – user-scoped CRUD endpoints with pagination, validation, and ownership checks
