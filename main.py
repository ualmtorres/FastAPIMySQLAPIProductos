from fastapi import FastAPI
from routes import base

app = FastAPI(
    title="Products and Reviews API",
    description="API for managing products and reviews using FastAPI and MySQL",
    version="1.0.0"
)


app.include_router(base.router)