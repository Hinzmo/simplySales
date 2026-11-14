### Setup ###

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
   - `JWT_SECRET` – any secret string you choose
   - `DATABASE_PATH_DEV` – full path to your local dev database file
   - `DATABASE_PATH_TEST` – full path to your test database file
   - `DATABASE_PATH_PROD` – full path to your prod database file (if you use one locally)

## Migrations

Database migrations will be managed with Flask-Migrate / Alembic.
Once models are defined, this section will document how to create and apply migrations.