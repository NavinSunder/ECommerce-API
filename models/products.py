from sqlalchemy import Boolean, Column, Integer, String, Text, Numeric, DateTime, func
from database import Base

class Products(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    product_name = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    price = Column(Numeric(10,2) , nullable=False)
    quantity = Column(Integer, nullable=False, default=0)
    category = Column(String, nullable=False)
    is_available = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)