from sqlalchemy import Column, Integer, String, DateTime
from datetime import datetime
from database import Base
from pydantic import BaseModel, ConfigDict

class Customer(Base):
    __tablename__ = "customers"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    email = Column(String, unique=True, index=True)
    address = Column(String)
    created_at = Column(String) # Storing as string to match mock server format

class CustomerBase(BaseModel):
    name: str
    email: str
    address: str
    created_at: str

class CustomerCreate(CustomerBase):
    id: int

class CustomerRead(CustomerBase):
    id: int
    model_config = ConfigDict(from_attributes=True)
