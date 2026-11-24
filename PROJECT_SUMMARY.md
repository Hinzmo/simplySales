Core Resource:

Company / Account (sales CRM accounts). Tracks company name, important contacts, industry/type, and deal status (open, pending, closed). Each company is strictly owned by a single salesperson so users only see their own accounts (docs/project_pitch.md).

Current Models:

User is currently the only model (app/models.py): id, username, password_hash, created_at, and role. The core company model has not yet been defined in code.

How Auth Works:

Stateless JWTs via Authorization: Bearer <token> headers (no session cookies).
Tokens issued by: POST /login in app/routes/auth.py, containing sub (user ID), exp (15-minute expiration), and role.
Route protection: The @require_auth decorator in app/middleware/require_auth.py decodes the token and sets g.current_user_id.

Where Files Live:

App factory & configs: app/init.py, app/config.py, app/extensions.py
Database models: app/models.py
Auth routes & middleware: app/routes/auth.py, app/middleware/require_auth.py
Main API routes: app/routes/init.py
Pitch & specs: docs/project_pitch.md
Database migrations: migrations/

Next Step:

Define the core resource model (Company) with user ownership in app/models.py (including an owner_id foreign key referencing users.id), generate and apply the migration with Flask-Migrate, and create the user-scoped CRUD routes (e.g. POST /companies, GET /companies).