import pytest
import pytest_asyncio
import httpx
from httpx import AsyncClient, ASGITransport
from main import app
from database import Base, engine, get_db
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
import os

# Use a separate test database
TEST_DATABASE_URL = "sqlite+aiosqlite:///./test_pipeline.db"
test_engine = create_async_engine(TEST_DATABASE_URL)
TestAsyncSessionLocal = async_sessionmaker(test_engine, expire_on_commit=False, class_=AsyncSession)

@pytest_asyncio.fixture
async def db_session():
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    async with TestAsyncSessionLocal() as session:
        yield session
    
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

@pytest.fixture
def override_get_db(db_session):
    async def _get_db():
        yield db_session
    return _get_db

@pytest_asyncio.fixture
async def client(override_get_db):
    app.dependency_overrides[get_db] = override_get_db
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac
    app.dependency_overrides.clear()

@pytest.mark.asyncio
async def test_get_customers_empty(client):
    response = await client.get("/api/customers")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 0
    assert len(data["data"]) == 0

@pytest.mark.asyncio
async def test_ingest_mocked(client, respx_mock):
    # respx is great for mocking httpx
    mock_data = {
        "data": [
            {"id": 1, "name": "Test User", "email": "test@example.com", "address": "123 Test St", "created_at": "2023-01-01"}
        ]
    }
    respx_mock.get("http://localhost:5000/api/customers?page=1&limit=100").mock(
        return_value=httpx.Response(200, json=mock_data)
    )
    
    response = await client.post("/api/ingest")
    assert response.status_code == 200
    assert response.json()["ingested"] == 1
    
    # Verify it exists now
    get_resp = await client.get("/api/customers")
    assert get_resp.json()["total"] == 1
    assert get_resp.json()["data"][0]["name"] == "Test User"
