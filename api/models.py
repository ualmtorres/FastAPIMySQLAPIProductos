from pydantic import BaseModel
from typing import Optional, List

# Modelos Pydantic para API

class User(BaseModel):
    username: str
    email: str

class UserResponse(User):
    id: int

class Product(BaseModel):
    name: str
    description: str
    price: float
    categoryId: Optional[int] = None

class ProductResponse(Product):
    id: int

class Category(BaseModel):
    name: str
    description: str
    parentId: Optional[int] = None

class CategoryResponse(Category):
    id: int
    children: Optional[List['CategoryResponse']] = None

class Review(BaseModel):
    productId: int
    userId: int
    rating: float
    comment: Optional[str] = None

class ReviewResponse(Review):
    id: int

