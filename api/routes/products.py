import logging
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from mysql.connector.abstracts import MySQLConnectionAbstract
from database import get_db
from models import Product, ProductResponse

router = APIRouter()
logger = logging.getLogger("uvicorn")


DEFAULT_PAGE_SIZE = 10
MAX_PAGE_SIZE = 100


# Route to list all products, with optional filtering by name and categoryId, and pagination
@router.get("/", response_model=list[ProductResponse])
async def list_products(
    name: Optional[str] = Query(default=None, description="Filter by product name (partial match)"),
    categoryId: Optional[int] = Query(default=None, description="Filter by category ID"),
    page: int = Query(default=1, ge=1, description="Page number (1-based)"),
    pageSize: int = Query(default=DEFAULT_PAGE_SIZE, ge=1, le=MAX_PAGE_SIZE, description="Number of results per page"),
    conn: MySQLConnectionAbstract = Depends(get_db),
):
    logger.info("GET /products - name=%r categoryId=%r page=%d pageSize=%d", name, categoryId, page, pageSize)
    query = "SELECT id, name, description, price, categoryId FROM products WHERE 1=1"
    params: list = []
    if name is not None:
        query += " AND name LIKE %s"
        params.append(f"%{name}%")
    if categoryId is not None:
        query += " AND categoryId = %s"
        params.append(categoryId)
    query += " LIMIT %s OFFSET %s"
    params.extend([pageSize, (page - 1) * pageSize])
    cursor = conn.cursor(dictionary=True)
    cursor.execute(query, params)
    rows = cursor.fetchall()
    logger.info("GET /products - returned %d products (page %d, pageSize %d)", len(rows), page, pageSize)
    return rows


# Route to get a single product by ID
@router.get("/{product_id}", response_model=ProductResponse)
async def get_product(product_id: int, conn: MySQLConnectionAbstract = Depends(get_db)):
    logger.info("GET /products/%d", product_id)
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT id, name, description, price, categoryId FROM products WHERE id = %s",
        (product_id,),
    )
    row = cursor.fetchone()
    if row is None:
        logger.warning("GET /products/%d - not found", product_id)
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    logger.info("GET /products/%d - found product '%s'", product_id, row["name"])
    return row


# Route to create a new product
@router.post("/", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
async def create_product(product: Product, conn: MySQLConnectionAbstract = Depends(get_db)):
    logger.info("POST /products - creating product '%s'", product.name)
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO products (name, description, price, categoryId) VALUES (%s, %s, %s, %s)",
            (product.name, product.description, product.price, product.categoryId),
        )
        conn.commit()
    except Exception as e:
        conn.rollback()
        if "foreign key constraint" in str(e).lower():
            logger.warning("POST /products - invalid categoryId=%d", product.categoryId)
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Invalid categoryId")
        logger.exception("POST /products - unexpected error creating product '%s'", product.name)
        raise
    new_id = cursor.lastrowid
    logger.info("POST /products - created product id=%d '%s'", new_id, product.name)
    return ProductResponse(id=new_id, **product.model_dump())


# Route to update an existing product by ID
@router.put("/{product_id}", response_model=ProductResponse)
async def update_product(product_id: int, product: Product, conn: MySQLConnectionAbstract = Depends(get_db)):
    logger.info("PUT /products/%d - updating to name='%s'", product_id, product.name)
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id FROM products WHERE id = %s", (product_id,))
    if cursor.fetchone() is None:
        logger.warning("PUT /products/%d - not found", product_id)
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    try:
        cursor.execute(
            "UPDATE products SET name = %s, description = %s, price = %s, categoryId = %s WHERE id = %s",
            (product.name, product.description, product.price, product.categoryId, product_id),
        )
        conn.commit()
    except Exception as e:
        conn.rollback()
        if "foreign key constraint" in str(e).lower():
            logger.warning("PUT /products/%d - invalid categoryId=%d", product_id, product.categoryId)
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Invalid categoryId")
        logger.exception("PUT /products/%d - unexpected error", product_id)
        raise
    logger.info("PUT /products/%d - updated successfully", product_id)
    return ProductResponse(id=product_id, **product.model_dump())


# Route to delete a product by ID
@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_product(product_id: int, conn: MySQLConnectionAbstract = Depends(get_db)):
    logger.info("DELETE /products/%d", product_id)
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM products WHERE id = %s", (product_id,))
    if cursor.fetchone() is None:
        logger.warning("DELETE /products/%d - not found", product_id)
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    cursor.execute("DELETE FROM products WHERE id = %s", (product_id,))
    conn.commit()
    logger.info("DELETE /products/%d - deleted successfully", product_id)
