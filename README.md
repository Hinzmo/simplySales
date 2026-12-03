### Setup

1. Clone the repository and enter the project folder:
   ```bash
   git clone https://github.com/Hinzmo/simplySales
   cd simplySales
   ```

2. Install dependencies (from the project root):
   ```bash
   pip install -r requirements.txt
   ```

## Environment variables

1. Copy the example file to create your local `.env`:
   ```bash
   cp .env.example .env
   ```

2. Open `.env` and set values for:

   ```env
   # Used by the app in all environments
   JWT_SECRET_KEY="change-me-in-dev"

   # Used when connecting to Postgres (e.g. in Docker Compose)
   DATABASE_URL="postgresql+psycopg://USERNAME_EX:PASSWORD_EX@db:5432/DB_EX"

   # Optional: only for non-Docker SQLite local dev
   # DATABASE_PATH_DEV="/path/to/your/dev_db"
   # DATABASE_PATH_TEST="/path/to/your/test_db"
   # DATABASE_PATH_PROD="/path/to/your/prod_db"
   ```

## Migrations

Database migrations are managed with Flask-Migrate / Alembic.

To apply migrations:

```bash
flask db upgrade

Running with Docker Compose
1. Environment variables

All environment variables for the Docker setup are defined in docker-compose.yml.


For local development, you should set:


JWT_SECRET_KEY – any secret string (used to sign JWTs)

DATABASE_URL – Postgres connection string in this format:

postgresql+psycopg://<user>:<password>@db:5432/<database>


The default docker-compose.yml uses placeholder values like:

Yaml
DATABASE_URL: postgresql+psycopg://USERNAME_EX:PASSWORD_EX@db:5432/DB_EX
JWT_SECRET_KEY: "DEVPASS"
2. Start the app and database

From the project root:

Bash
docker compose up --build
This will:


build the web image from the Dockerfile
start the web service on http://localhost:8000
start a Postgres 16 database as the db service

3. Run database migrations

With the services running, apply the migrations inside the web container:

Bash
docker compose exec web flask db upgrade
You should see Alembic log lines like Running upgrade ... Add users table, etc.


4. Verify the API

With everything running, you can test the API from your host.


Check a basic endpoint (adjust path to match your app):

curl -i http://localhost:8000/
Log in to get a JWT:

curl -i http://localhost:8000/login \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "admin"}'
Use the returned token to hit a protected endpoint, e.g. create a company:

curl -i http://localhost:8000/companies \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <your-token-here>" \
  -d '{"name": "...", "contact": "...", "revenue": 12345}'

5. Persistence check

To confirm that Postgres data is persisted via the pg_data volume:


Create at least one company record as above.

Stop and restart the services:

docker compose down
docker compose up -d
List companies again (using the same user and a fresh token):

curl -i http://localhost:8000/companies

You should still see the company you created before the restart.



I’d suggest:

1. Fix `.env.example` to be just the env vars as above.
2. Replace your README sections with the cleaned‑up version (then adjust wording if you like).
3. Run:

   ```bash
   git status --short
