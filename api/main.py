# from routes import base
from routes import base, categories, products, users
from fastapi import FastAPI
from routes import reviews
from init_db import create_tables

# Initialize FastAPI app
app = FastAPI(
    title="Products API",
    description="API for managing products using FastAPI and MySQL",
    version="1.0.0"
)

@app.on_event("startup")
def startup():
    create_tables()

app.include_router(base.router)
app.include_router(users.router, prefix="/users", tags=["Users"])
app.include_router(products.router, prefix="/products", tags=["Products"])
app.include_router(categories.router, prefix="/categories", tags=["Categories"])
app.include_router(reviews.router, prefix="/reviews", tags=["Reviews"])
