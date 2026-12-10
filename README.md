# Employee Management API

A REST API for employee management built with FastAPI, Pydantic validation, and pytest.

## Requirements

- Python 3.10+

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
```

## Run the server

```bash
uvicorn app.main:app --reload
```

The API is served at `http://localhost:8000`.

## API documentation

FastAPI auto-generates interactive docs:

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
- OpenAPI schema: `http://localhost:8000/openapi.json`

## Endpoints

| Method   | Path                    | Description                                   |
|----------|-------------------------|-----------------------------------------------|
| `GET`    | `/health`               | Health check                                  |
| `POST`   | `/employees`            | Add an employee (returns `201`)               |
| `GET`    | `/employees`            | List employees (`?department=` filter)        |
| `GET`    | `/employees/{id}`       | Retrieve employee details                     |
| `PUT`    | `/employees/{id}`       | Update employee information (partial updates) |
| `DELETE` | `/employees/{id}`       | Delete an employee (returns `204`)            |

### Employee schema

```json
{
  "name": "Jane Doe",
  "email": "jane.doe@example.com",
  "department": "engineering",
  "role": "Software Engineer",
  "salary": 75000.0
}
```

`department` must be one of: `engineering`, `product`, `design`, `hr`, `finance`, `sales`, `marketing`.

Invalid payloads are rejected with `422 Unprocessable Entity`; unknown employee IDs return `404 Not Found`.

## Web UI (Streamlit)

A Streamlit frontend for the API is included. With the API running:

```bash
streamlit run ui/app.py
```

Opens at `http://localhost:8501` — list, filter, add, edit, and delete employees. The API URL can be changed in the sidebar (default `http://localhost:8000`).

## Tests

```bash
pytest
```

## Project layout

```
app/
  __init__.py
  main.py      # FastAPI app and routes
  models.py    # Pydantic models
  store.py     # In-memory employee storage
ui/
  app.py       # Streamlit frontend
tests/
  test_employees.py
requirements.txt
requirements-dev.txt
```

Data is held in memory and resets when the server restarts.
