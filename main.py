from fastapi import FastAPI
from routes import base
import models
from database import engine, Base
from routes import products, categories


Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Products API",
    description="API for managing products using FastAPI and MySQL",
    version="1.0.0"
)
app.include_router(base.router)
app.include_router(products.router, prefix="/products", tags=["Products"])
app.include_router(categories.router, prefix="/categories", tags=["Categories"])