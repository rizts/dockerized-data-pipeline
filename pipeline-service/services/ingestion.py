import httpx
import os
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from models.customer import Customer, CustomerCreate

MOCK_SERVER_URL = os.getenv("MOCK_SERVER_URL", "http://localhost:5000")

async def ingest_customers(db: AsyncSession):
    async with httpx.AsyncClient() as client:
        # Fetching first 100 for simplicity in this assessment
        response = await client.get(f"{MOCK_SERVER_URL}/api/customers?page=1&limit=100")
        if response.status_code != 200:
            return {"error": "Failed to fetch from mock server"}
        
        data = response.json().get("data", [])
        ingested_count = 0
        
        for item in data:
            # Check if exists
            result = await db.execute(select(Customer).filter(Customer.id == item["id"]))
            existing = result.scalars().first()
            
            if not existing:
                new_customer = Customer(
                    id=item["id"],
                    name=item["name"],
                    email=item["email"],
                    address=item["address"],
                    created_at=item["created_at"]
                )
                db.add(new_customer)
                ingested_count += 1
        
        await db.commit()
        return {"status": "success", "ingested": ingested_count}
