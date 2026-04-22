from database import get_connection
import logging

logger = logging.getLogger("uvicorn")

# Create tables if they don't exist (plain DDL, no ORM)
CREATE_TABLES_SQL = [
    """
    CREATE TABLE IF NOT EXISTS users (
        id          INT AUTO_INCREMENT PRIMARY KEY,
        username    VARCHAR(255) NOT NULL UNIQUE,
        email       VARCHAR(255) NOT NULL UNIQUE
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS categories (
        id          INT AUTO_INCREMENT PRIMARY KEY,
        name        VARCHAR(255) NOT NULL,
        description TEXT,
        parentId    INT,
        FOREIGN KEY (parentId) REFERENCES categories(id) ON DELETE SET NULL
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS products (
        id          INT AUTO_INCREMENT PRIMARY KEY,
        name        VARCHAR(255) NOT NULL,
        description TEXT,
        price       DOUBLE NOT NULL,
        categoryId  INT,
        FOREIGN KEY (categoryId) REFERENCES categories(id) ON DELETE SET NULL
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS reviews (
        id          INT AUTO_INCREMENT PRIMARY KEY,
        productId   INT NOT NULL,
        userId      INT NOT NULL,
        rating      DOUBLE NOT NULL,
        comment     TEXT,
        FOREIGN KEY (productId) REFERENCES products(id) ON DELETE CASCADE,
        FOREIGN KEY (userId) REFERENCES users(id)
    )
    """,
]

# Initialize database tables
def create_tables():
    conn = get_connection()
    try:
        cursor = conn.cursor()
        for sql in CREATE_TABLES_SQL:
            cursor.execute(sql)
        conn.commit()
        logger.info("Tablas creadas/verificadas correctamente")
    except Exception:
        logger.exception("Error al crear tablas")
        raise
    finally:
        conn.close()
