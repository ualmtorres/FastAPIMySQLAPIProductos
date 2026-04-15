from fastapi import FastAPI
from routes import base
import models
from database import engine, Base

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Products and Reviews API",
    description="API for managing products and reviews using FastAPI and MySQL",
    version="1.0.0"
)
app.include_router(base.router)