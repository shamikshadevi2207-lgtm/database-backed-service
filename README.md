# Database-Backed Inventory Service (T3)

A beginner-friendly REST API built with **Python, FastAPI, and SQLite**. It stores inventory records in a local database and supports all CRUD operations.

## Features

- SQLite database and automatic table creation
- Create, read, update, and delete products
- Request validation with Pydantic
- Interactive Swagger documentation
- Health-check endpoint
- Parameterized SQL queries
- 404 responses for products that do not exist

## Project structure

```
database-backed-service/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
└── test_app.py
```

The `inventory.db` database file is created automatically when the API starts. It is intentionally excluded from Git so local database data is not committed.

## Run in GitHub Codespaces or locally

1. Open the repository in GitHub Codespaces, or clone it locally.
2. Open a terminal.
3. Create and activate a virtual environment (optional but recommended):

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   ```

   On Windows PowerShell use `.venv\\Scripts\\Activate.ps1`.

4. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

5. Start the API:

   ```bash
   uvicorn app:app --reload
   ```

6. Open the forwarded port 8000 in Codespaces, then visit `/docs` for Swagger UI.

For local development, open:

- API: http://127.0.0.1:8000
- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc
- Health check: http://127.0.0.1:8000/health

## API endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/products` | Add a product |
| GET | `/products` | List all products |
| GET | `/products/{product_id}` | Get one product |
| PUT | `/products/{product_id}` | Update a product |
| DELETE | `/products/{product_id}` | Delete a product |
| GET | `/health` | Check API status |

## Example request

Use `POST /products` in Swagger UI with:

```json
{
  "name": "Laptop",
  "price": 45000,
  "quantity": 10
}
```

A successful response includes the generated product ID:

```json
{
  "id": 1,
  "name": "Laptop",
  "price": 45000.0,
  "quantity": 10
}
```

Validation rules: product name must contain 2–100 characters, price must be greater than zero, and quantity cannot be negative.

## Run tests

```bash
pytest -v
```

## Database

SQLite is included with Python, so no separate database server is required. The default database file is `inventory.db`. To use a different SQLite file, set the `DATABASE_PATH` environment variable before starting the app.

## T3 learning outcomes

This project demonstrates database connectivity, table creation, SQL INSERT/SELECT/UPDATE/DELETE operations, API integration, request validation, and interactive API documentation.

**Main output: Database-backed service.**
