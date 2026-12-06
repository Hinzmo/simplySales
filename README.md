# Simply-Sales API

A lightweight Flask CRM API where salespeople manage their own companies.

## Setup

1. Clone the repository and enter the project folder:
   ```bash
   git clone https://github.com/Hinzmo/simplySales
   cd simplySales
   ```

2. Create a virtual environment and install dependencies:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

## Environment variables

1. Copy the example file to create your local `.env`:
   ```bash
   cp .env.example .env
   ```

2. Set values in `.env`:
   ```env
   APP_ENV="development"
   JWT_SECRET_KEY="change-me-to-a-random-string-at-least-32-chars"
   DATABASE_URL="sqlite:///dev_sales.db"
   TEST_DATABASE_URL="sqlite:///test_sales.db"
   ```

## Local Migrations & Running

Apply migrations and start the dev server:
```bash
python -m flask --app "app:create_app()" db upgrade
python -m flask --app "app:create_app()" run --port 8000
```

## Running with Docker Compose

1. Start the app and Postgres database (migrations run automatically on container startup):
   ```bash
   docker compose up --build
   ```

2. Optionally seed an admin user inside the running `web` container:
   ```bash
   docker compose exec web flask --app "app:create_app()" create-admin
   ```

3. Verify the API:
   ```bash
   curl -i http://localhost:8000/ping

   curl -i -X POST http://localhost:8000/register \
     -H "Content-Type: application/json" \
     -d '{"username": "salesrep1", "password": "password123"}'

   curl -i -X POST http://localhost:8000/login \
     -H "Content-Type: application/json" \
     -d '{"username": "salesrep1", "password": "password123"}'

   curl -i -X POST http://localhost:8000/companies \
     -H "Content-Type: application/json" \
     -H "Authorization: Bearer <your-token-here>" \
     -d '{"name": "Acme Corp", "contact": "jane@acme.com", "revenue": 12345}'

   curl -i http://localhost:8000/companies \
     -H "Authorization: Bearer <your-token-here>"
   ```

## Running Tests

```bash
python -m unittest discover -s tests -v
```
