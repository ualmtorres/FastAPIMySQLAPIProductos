import logging

from fastapi import APIRouter, Depends, HTTPException, status
from mysql.connector.abstracts import MySQLConnectionAbstract
from database import get_db
from models import User, UserResponse

router = APIRouter()
logger = logging.getLogger("uvicorn")

# CRUD endpoints for User resource
# Route to list all users
@router.get("/", response_model=list[UserResponse])
async def list_users(conn: MySQLConnectionAbstract = Depends(get_db)):
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id, username, email FROM users")
    rows = cursor.fetchall()
    logger.info("GET /users - returned %d users", len(rows))
    return rows

# Route to get a single user by ID
@router.get("/{user_id}", response_model=UserResponse)
async def get_user(user_id: int, conn: MySQLConnectionAbstract = Depends(get_db)):
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id, username, email FROM users WHERE id = %s", (user_id,))
    row = cursor.fetchone()
    if row is None:
        logger.warning("GET /users/%d - not found", user_id)
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    logger.info("GET /users/%d - found user '%s'", user_id, row["username"])
    return row

# Route to create a new user
@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(user: User, conn: MySQLConnectionAbstract = Depends(get_db)):
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO users (username, email) VALUES (%s, %s)",
            (user.username, user.email),
        )
        conn.commit()
    except Exception as e:
        conn.rollback()
        if "Duplicate entry" in str(e):
            logger.warning("POST /users - conflict: username or email already exists ('%s')", user.username)
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Username or email already exists")
        logger.exception("POST /users - unexpected error creating user '%s'", user.username)
        raise
    new_id = cursor.lastrowid
    logger.info("POST /users - created user id=%d '%s'", new_id, user.username)
    return UserResponse(id=new_id, **user.model_dump())

# Route to update an existing user by ID
@router.put("/{user_id}", response_model=UserResponse)
async def update_user(user_id: int, user: User, conn: MySQLConnectionAbstract = Depends(get_db)):
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id FROM users WHERE id = %s", (user_id,))
    if cursor.fetchone() is None:
        logger.warning("PUT /users/%d - not found", user_id)
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    try:
        cursor.execute(
            "UPDATE users SET username = %s, email = %s WHERE id = %s",
            (user.username, user.email, user_id),
        )
        conn.commit()
    except Exception as e:
        conn.rollback()
        if "Duplicate entry" in str(e):
            logger.warning("PUT /users/%d - conflict: username or email already exists", user_id)
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Username or email already exists")
        logger.exception("PUT /users/%d - unexpected error", user_id)
        raise
    logger.info("PUT /users/%d - updated successfully", user_id)
    return UserResponse(id=user_id, **user.model_dump())


# Route to delete a user by ID
@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(user_id: int, conn: MySQLConnectionAbstract = Depends(get_db)):
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM users WHERE id = %s", (user_id,))
    if cursor.fetchone() is None:
        logger.warning("DELETE /users/%d - not found", user_id)
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    cursor.execute("DELETE FROM users WHERE id = %s", (user_id,))
    conn.commit()
    logger.info("DELETE /users/%d - deleted successfully", user_id)