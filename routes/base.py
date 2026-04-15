from fastapi import APIRouter

router = APIRouter()

# Define a test API endpoint
@router.get("/")
async def root():
    return {
        "service": "Product API",
        "version": "1.0.0",
        "docs": "/docs",
        "openapi": "/openapi.json",
        "health": "/health",
        "_links": {
            "self": {"href": "/"},
            "products": {"href": "/products"},
            "categories": {"href": "/categories"},
        }
    }

@router.get("/health")
async def health_check():
    return {"status": "ok"}