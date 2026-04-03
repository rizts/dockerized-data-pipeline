from fastapi import FastAPI, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from database import get_db, init_db
from models.customer import Customer, CustomerRead
from services.ingestion import ingest_customers
from contextlib import asynccontextmanager
from typing import List

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize DB (creates tables)
    print("Initializing Database...")
    try:
        await init_db()
        print("Database initialized successfully.")
    except Exception as e:
        print(f"DATABASE INITIALIZATION ERROR: {e}")
    yield

app = FastAPI(lifespan=lifespan)

@app.post("/api/ingest")
async def rune_ingest(db: AsyncSession = Depends(get_db)):
    result = await ingest_customers(db)
    if "error" in result:
        raise HTTPException(status_code=500, detail=result["error"])
    return result

@app.get("/api/customers", response_model=dict)
async def get_customers(
    db: AsyncSession = Depends(get_db), 
    page: int = Query(1, ge=1), 
    limit: int = Query(10, ge=1)
):
    offset = (page - 1) * limit
    
    # Get total count
    count_query = select(func.count()).select_from(Customer)
    total_result = await db.execute(count_query)
    total = total_result.scalar()
    
    # Get paged data
    query = select(Customer).offset(offset).limit(limit)
    result = await db.execute(query)
    customers = result.scalars().all()
    
    return {
        "data": [CustomerRead.model_validate(c) for c in customers],
        "total": total,
        "page": page,
        "limit": limit,
        "total_pages": (total + limit - 1) // limit if total > 0 else 0
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
