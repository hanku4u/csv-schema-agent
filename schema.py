"""
Define your expected CSV schema here using Pydantic models.
"""
from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import date


class UserRecord(BaseModel):
    """Example schema for a user CSV file."""
    
    user_id: int = Field(description="Unique user identifier")
    name: str = Field(description="Full name of the user")
    email: str = Field(description="Email address")
    age: Optional[int] = Field(default=None, description="User age")
    signup_date: date = Field(description="Date when user signed up (YYYY-MM-DD)")
    is_active: bool = Field(default=True, description="Whether user is active")
    
    @field_validator('email')
    @classmethod
    def validate_email(cls, v: str) -> str:
        if '@' not in v:
            raise ValueError('Invalid email address')
        return v.lower()
    
    @field_validator('age')
    @classmethod
    def validate_age(cls, v: Optional[int]) -> Optional[int]:
        if v is not None and (v < 0 or v > 150):
            raise ValueError('Age must be between 0 and 150')
        return v


# You can define multiple schemas here
class ProductRecord(BaseModel):
    """Example schema for a product CSV file."""
    
    product_id: str = Field(description="Unique product identifier")
    name: str = Field(description="Product name")
    price: float = Field(description="Product price in USD")
    quantity: int = Field(default=0, description="Available quantity")
    category: str = Field(description="Product category")
    
    @field_validator('price')
    @classmethod
    def validate_price(cls, v: float) -> float:
        if v < 0:
            raise ValueError('Price cannot be negative')
        return round(v, 2)


# Map schema names to classes for easy lookup
SCHEMAS = {
    'user': UserRecord,
    'product': ProductRecord,
}
