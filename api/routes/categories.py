import logging
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from mysql.connector.abstracts import MySQLConnectionAbstract
from database import get_db
from models import Category, CategoryResponse

router = APIRouter()
logger = logging.getLogger("uvicorn")


def _build_tree(rows: list[dict], parent_id: Optional[int] = None) -> list[CategoryResponse]:
    """Recursively build a tree of CategoryResponse from a flat list of rows."""
    return [
        CategoryResponse(
            id=row["id"],
            name=row["name"],
            description=row["description"],
            parentId=row["parentId"],
            children=_build_tree(rows, parent_id=row["id"]),
        )
        for row in rows
        if row["parentId"] == parent_id
    ]


# Route to list all categories as a tree
@router.get("/", response_model=list[CategoryResponse])
async def list_categories(conn: MySQLConnectionAbstract = Depends(get_db)):
    logger.info("GET /categories - listing all categories")
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id, name, description, parentId FROM categories")
    rows = cursor.fetchall()
    tree = _build_tree(rows)
    logger.info("GET /categories - returned %d root categories", len(tree))
    return tree


# Route to get a single category by ID
@router.get("/{category_id}", response_model=CategoryResponse)
async def get_category(category_id: int, conn: MySQLConnectionAbstract = Depends(get_db)):
    logger.info("GET /categories/%d", category_id)
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT id, name, description, parentId FROM categories WHERE id = %s",
        (category_id,),
    )
    row = cursor.fetchone()
    if row is None:
        logger.warning("GET /categories/%d - not found", category_id)
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
    # Fetch all rows to build children subtree
    cursor.execute("SELECT id, name, description, parentId FROM categories")
    all_rows = cursor.fetchall()
    children = _build_tree(all_rows, parent_id=category_id)
    result = CategoryResponse(**row, children=children)
    logger.info("GET /categories/%d - found category '%s'", category_id, row["name"])
    return result


# Route to create a new category
@router.post("/", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED)
async def create_category(category: Category, conn: MySQLConnectionAbstract = Depends(get_db)):
    logger.info("POST /categories - creating category '%s'", category.name)
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO categories (name, description, parentId) VALUES (%s, %s, %s)",
            (category.name, category.description, category.parentId),
        )
        conn.commit()
    except Exception as e:
        conn.rollback()
        if "foreign key constraint" in str(e).lower():
            logger.warning("POST /categories - invalid parentId=%s", category.parentId)
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Invalid parentId")
        logger.exception("POST /categories - unexpected error creating category '%s'", category.name)
        raise
    new_id = cursor.lastrowid
    logger.info("POST /categories - created category id=%d '%s'", new_id, category.name)
    return CategoryResponse(id=new_id, **category.model_dump(), children=[])


# Route to update an existing category by ID
@router.put("/{category_id}", response_model=CategoryResponse)
async def update_category(category_id: int, category: Category, conn: MySQLConnectionAbstract = Depends(get_db)):
    logger.info("PUT /categories/%d - updating to name='%s'", category_id, category.name)
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id FROM categories WHERE id = %s", (category_id,))
    if cursor.fetchone() is None:
        logger.warning("PUT /categories/%d - not found", category_id)
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
    if category.parentId == category_id:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="A category cannot be its own parent")
    try:
        cursor.execute(
            "UPDATE categories SET name = %s, description = %s, parentId = %s WHERE id = %s",
            (category.name, category.description, category.parentId, category_id),
        )
        conn.commit()
    except Exception as e:
        conn.rollback()
        if "foreign key constraint" in str(e).lower():
            logger.warning("PUT /categories/%d - invalid parentId=%s", category_id, category.parentId)
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Invalid parentId")
        logger.exception("PUT /categories/%d - unexpected error", category_id)
        raise
    logger.info("PUT /categories/%d - updated successfully", category_id)
    return CategoryResponse(id=category_id, **category.model_dump(), children=[])


# Route to delete a category by ID
@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_category(category_id: int, conn: MySQLConnectionAbstract = Depends(get_db)):
    logger.info("DELETE /categories/%d", category_id)
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM categories WHERE id = %s", (category_id,))
    if cursor.fetchone() is None:
        logger.warning("DELETE /categories/%d - not found", category_id)
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
    try:
        cursor.execute("DELETE FROM categories WHERE id = %s", (category_id,))
        conn.commit()
    except Exception as e:
        conn.rollback()
        if "foreign key constraint" in str(e).lower():
            logger.warning("DELETE /categories/%d - has dependent records", category_id)
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Category has dependent products or subcategories")
        logger.exception("DELETE /categories/%d - unexpected error", category_id)
        raise
    logger.info("DELETE /categories/%d - deleted successfully", category_id)
