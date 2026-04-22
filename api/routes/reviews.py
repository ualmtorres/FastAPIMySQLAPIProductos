import logging
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from mysql.connector.abstracts import MySQLConnectionAbstract
from database import get_db
from models import Review, ReviewResponse

router = APIRouter()
logger = logging.getLogger("uvicorn")


DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100


# Route to list all reviews, with optional filtering by productId and userId, and pagination
@router.get("/", response_model=list[ReviewResponse])
async def list_reviews(
    productId: Optional[int] = Query(default=None, description="Filter reviews by product ID"),
    userId: Optional[int] = Query(default=None, description="Filter reviews by user ID"),
    page: int = Query(default=1, ge=1, description="Page number (1-based)"),
    pageSize: int = Query(default=DEFAULT_PAGE_SIZE, ge=1, le=MAX_PAGE_SIZE, description="Number of results per page"),
    conn: MySQLConnectionAbstract = Depends(get_db),
):
    logger.info("GET /reviews - productId=%r userId=%r page=%d pageSize=%d", productId, userId, page, pageSize)
    query = "SELECT id, productId, userId, rating, comment FROM reviews WHERE 1=1"
    params: list = []
    if productId is not None:
        query += " AND productId = %s"
        params.append(productId)
    if userId is not None:
        query += " AND userId = %s"
        params.append(userId)
    query += " LIMIT %s OFFSET %s"
    params.extend([pageSize, (page - 1) * pageSize])
    cursor = conn.cursor(dictionary=True)
    cursor.execute(query, params)
    rows = cursor.fetchall()
    logger.info("GET /reviews - returned %d reviews (page %d, pageSize %d)", len(rows), page, pageSize)
    return rows


# Route to get a single review by ID
@router.get("/{review_id}", response_model=ReviewResponse)
async def get_review(review_id: int, conn: MySQLConnectionAbstract = Depends(get_db)):
    logger.info("GET /reviews/%d", review_id)
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT id, productId, userId, rating, comment FROM reviews WHERE id = %s",
        (review_id,),
    )
    row = cursor.fetchone()
    if row is None:
        logger.warning("GET /reviews/%d - not found", review_id)
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Review not found")
    logger.info("GET /reviews/%d - found review for productId=%d", review_id, row["productId"])
    return row


# Route to create a new review
@router.post("/", response_model=ReviewResponse, status_code=status.HTTP_201_CREATED)
async def create_review(review: Review, conn: MySQLConnectionAbstract = Depends(get_db)):
    logger.info("POST /reviews - creating review for productId=%d userId=%d", review.productId, review.userId)
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO reviews (productId, userId, rating, comment) VALUES (%s, %s, %s, %s)",
            (review.productId, review.userId, review.rating, review.comment),
        )
        conn.commit()
    except Exception as e:
        conn.rollback()
        if "foreign key constraint" in str(e).lower():
            logger.warning(
                "POST /reviews - invalid productId=%d or userId=%d",
                review.productId, review.userId,
            )
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Invalid productId or userId")
        logger.exception("POST /reviews - unexpected error")
        raise
    new_id = cursor.lastrowid
    logger.info("POST /reviews - created review id=%d", new_id)
    return ReviewResponse(id=new_id, **review.model_dump())


# Route to update an existing review by ID
@router.put("/{review_id}", response_model=ReviewResponse)
async def update_review(review_id: int, review: Review, conn: MySQLConnectionAbstract = Depends(get_db)):
    logger.info("PUT /reviews/%d", review_id)
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id FROM reviews WHERE id = %s", (review_id,))
    if cursor.fetchone() is None:
        logger.warning("PUT /reviews/%d - not found", review_id)
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Review not found")
    try:
        cursor.execute(
            "UPDATE reviews SET productId = %s, userId = %s, rating = %s, comment = %s WHERE id = %s",
            (review.productId, review.userId, review.rating, review.comment, review_id),
        )
        conn.commit()
    except Exception as e:
        conn.rollback()
        if "foreign key constraint" in str(e).lower():
            logger.warning("PUT /reviews/%d - invalid productId or userId", review_id)
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Invalid productId or userId")
        logger.exception("PUT /reviews/%d - unexpected error", review_id)
        raise
    logger.info("PUT /reviews/%d - updated successfully", review_id)
    return ReviewResponse(id=review_id, **review.model_dump())


# Route to delete a review by ID
@router.delete("/{review_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_review(review_id: int, conn: MySQLConnectionAbstract = Depends(get_db)):
    logger.info("DELETE /reviews/%d", review_id)
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM reviews WHERE id = %s", (review_id,))
    if cursor.fetchone() is None:
        logger.warning("DELETE /reviews/%d - not found", review_id)
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Review not found")
    cursor.execute("DELETE FROM reviews WHERE id = %s", (review_id,))
    conn.commit()
    logger.info("DELETE /reviews/%d - deleted successfully", review_id)
