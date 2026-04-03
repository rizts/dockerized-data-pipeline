# Backend Technical Assessment

Building a multi-service data pipeline with Flask, FastAPI, PostgreSQL, and Docker.

## Project Structure

```text
app/
├── docker-compose.yml
├── mock-server/
│   ├── app.py                # Flask Mock Data Server
│   ├── data/customers.json   # 50 records of sample data
│   ├── tests/                # Unit tests for Flask
│   └── Dockerfile
└── pipeline-service/
    ├── main.py               # FastAPI managed service
    ├── database.py           # DB logic (Async SQLAlchemy)
    ├── models/               # SQLAlchemy & Pydantic models
    ├── services/             # Ingestion service
    ├── tests/                # Unit tests for FastAPI (with mocking)
    └── Dockerfile
```

## Prerequisites

- [Docker](https://docs.docker.com/get-docker/)
- [Docker Compose](https://docs.docker.com/compose/install/)
- Python 3.12+ (for local development/testing)

## Configuration

The services are configured via environment variables in `docker-compose.yml`:

- `DATABASE_URL`: Connection string for PostgreSQL (`postgresql+asyncpg://...`)
- `MOCK_SERVER_URL`: URL of the Flask Mock Server.

## Installation & Running

### Using Docker (Recommended)

1. **Start the services:**
   ```bash
   docker-compose up --build -d
   ```

2. **Wait for deep-healthcheck:**
   The `pipeline-service` will wait for the PostgreSQL database to be healthy before starting.

3. **Verify the services:**
   - **Mock Server (Flask):** `http://localhost:5000/api/customers?page=1&limit=5`
   - **Pipeline Service (FastAPI):** `http://localhost:8000/api/customers?page=1&limit=5`

### Running Locally (Development)

1. **Create a virtual environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r mock-server/requirements.txt -r pipeline-service/requirements.txt respx pytest-asyncio aiosqlite
   ```

3. **Run Mock Server:**
   ```bash
   cd mock-server && python app.py
   ```

4. **Run Pipeline Service:**
   (Note: Defaults to SQLite for local development)
   ```bash
   cd pipeline-service && python main.py
   ```

## Ingestion Process

Once the services are running, trigger the data ingestion:

```bash
curl -X POST http://localhost:8000/api/ingest
```

This will fetch data from the Flask Mock Server and persist it into the PostgreSQL database.

## Running Unit Tests

### Flask Mock Server Tests
```bash
cd mock-server
PYTHONPATH=. pytest tests/test_app.py
```

### FastAPI Pipeline Service Tests
```bash
cd pipeline-service
PYTHONPATH=. pytest tests/test_main.py
```

## API Endpoints

### Mock Server (Flask)
- `GET /api/customers?page=X&limit=Y`: Returns raw paginated customer data.

### Pipeline Service (FastAPI)
- `POST /api/ingest`: Fetches data from Mock Server and saves to DB.
- `GET /api/customers?page=X&limit=Y`: Returns managed paginated data from DB.
