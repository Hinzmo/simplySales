Core Resource:

Company / Account: Stores company details (name, contact, revenue) scoped to a specific salesperson via owner_id. Sales reps only see and manage their own client accounts.

Current Models (app/models.py):

User: id, username, password_hash, created_at, role.
Company: id, name, contact, revenue, owner_id (foreign key referencing users.id).
(Successfully generated and applied in migration 401a26a59699_add_companies_table.py).

How Auth Works:

Stateless JWTs via Authorization: Bearer <token> headers.
Token issuance: POST /login in app/routes/auth.py generates a 15-minute token with claims for sub (user ID) and role.
Route protection: The @require_auth decorator in app/middleware/require_auth.py decodes the Bearer token and assigns g.current_user_id.

Where Files Live:

App Factory & Configuration: app/init.py, app/config.py, app/extensions.py
Models: app/models.py (User, Company)
Auth & Middleware: app/routes/auth.py, app/middleware/require_auth.py
API Routes: app/routes/init.py
Migrations: migrations/
Project Pitch: docs/project_pitch.md

Next Step You're On:

Build the user-scoped CRUD endpoints for companies in app/routes/init.py (or a new app/routes/companies.py blueprint):
GET/PUT/DELETE /companies/<id> – retrieve, update, or remove a company with an ownership check (ensuring users cannot view or mutate another rep's accounts, ownership checks aren't there yet). Added PATCH/DELETE for companies and document pre-ownership behavior. Updated: Added ownership so boundaries for users are real now. Added in format 400,403 and 404 responses for clear and consistent information.
Added pagination. Refactored to separate routes. dockerfiles and container along with the ignore files 

Deployment:

Environment variables (prod)

DATABASE_URL → Neon URL in postgresql+psycopg://...neondb?sslmode=require form
JWT_SECRET_KEY → any strong secret string
How to deploy to Render

Branch: main
Environment: Docker
Dockerfile CMD: sh -c "gunicorn app:create_app() --bind 0.0.0.0:${PORT:-8000}"
Push to GitHub → Render auto‑deploys from main.
How to run migrations on Neon

Locally:

export DATABASE_URL='postgresql+psycopg://...neondb?sslmode=require'
flask db upgrade
unset DATABASE_URL
Smoke test (local vs live)

Local (Docker):

curl -i -X POST http://localhost:8000/register ...
curl -i -X POST http://localhost:8000/login ...
Live (Render):

curl -i -X POST https://simplysales.onrender.com/register ...
curl -i -X POST https://simplysales.onrender.com/login ...
Expect: 201 for register, 200 with {"access_token": ...} for login in both.
