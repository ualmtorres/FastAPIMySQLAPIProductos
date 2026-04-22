# Products & Reviews API — FastAPI + MySQL + Streamlit

API REST completa para gestionar **usuarios, categorías, productos y reseñas**, construida con FastAPI y MySQL. Incluye una aplicación web de administración con Streamlit.

---

## Arquitectura

```mermaid
flowchart LR

streamlit["🖥️ Streamlit<br/>app (:80)"]
fastapi["🐍 FastAPI (8000)<br/>Uvicorn"]
mysql["🗄️ MySQL 8"]

streamlit -->|HTTP| fastapi
fastapi -->|SQL| mysql
```

Tres servicios Docker:
| Servicio | Puerto | Descripción |
|----------|--------|-------------|
| `mysql`  | 3306   | Base de datos MySQL 8.0 con persistencia local |
| `python` | 8000   | API FastAPI + Uvicorn |
| `app`    | 80     | Interfaz web Streamlit |

---

## Estructura del proyecto

```
api/
├── main.py              # Punto de entrada FastAPI
├── database.py          # Pool de conexiones MySQL
├── init_db.py           # Creación de tablas al arrancar
├── models.py            # Modelos Pydantic (request/response)
├── create_data.sh       # Script para poblar la BD con datos de ejemplo
└── routes/
    ├── base.py          # GET / y GET /health
    ├── users.py         # CRUD /users
    ├── categories.py    # CRUD /categories
    ├── products.py      # CRUD /products
    └── reviews.py       # CRUD /reviews
app/
└── main.py              # Aplicación Streamlit
setup-environment/
├── docker-compose.yml
├── Dockerfile           # Imagen para la API
├── Dockerfile.app       # Imagen para Streamlit
├── requirements.txt     # Dependencias de la API
└── requirements.app.txt # Dependencias de Streamlit
data/
└── mysql-data/          # Volumen local MySQL (persistencia)
```

---

## Endpoints de la API

### Base
| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/` | Bienvenida con enlaces HATEOAS |
| GET | `/health` | Health check |
| GET | `/docs` | Documentación Swagger UI |

### Usuarios — `/users`
| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/users/` | Listar todos los usuarios |
| GET | `/users/{id}` | Obtener usuario por ID |
| POST | `/users/` | Crear usuario |
| PUT | `/users/{id}` | Actualizar usuario |
| DELETE | `/users/{id}` | Eliminar usuario |

### Categorías — `/categories`
| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/categories/` | Listar categorías (árbol jerárquico) |
| GET | `/categories/{id}` | Obtener categoría con sus hijos |
| POST | `/categories/` | Crear categoría |
| PUT | `/categories/{id}` | Actualizar categoría |
| DELETE | `/categories/{id}` | Eliminar categoría |

### Productos — `/products`
| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/products/` | Listar productos con filtros y paginación |
| GET | `/products/{id}` | Obtener producto por ID |
| POST | `/products/` | Crear producto |
| PUT | `/products/{id}` | Actualizar producto |
| DELETE | `/products/{id}` | Eliminar producto |

Parámetros de consulta disponibles en `GET /products/`:
- `name` — búsqueda parcial por nombre (LIKE)
- `categoryId` — filtrar por categoría
- `page` — número de página (defecto: 1)
- `pageSize` — resultados por página (defecto: 20, máx: 100)

### Reseñas — `/reviews`
| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/reviews/` | Listar reseñas con filtros y paginación |
| GET | `/reviews/{id}` | Obtener reseña por ID |
| POST | `/reviews/` | Crear reseña |
| PUT | `/reviews/{id}` | Actualizar reseña |
| DELETE | `/reviews/{id}` | Eliminar reseña |

Parámetros de consulta disponibles en `GET /reviews/`:
- `productId` — filtrar por producto
- `userId` — filtrar por usuario
- `page` — número de página (defecto: 1)
- `pageSize` — resultados por página (defecto: 20, máx: 100)

---

## Esquema de la base de datos

```sql
users       (id, username UNIQUE, email UNIQUE)
categories  (id, name, description, parentId → categories.id)
products    (id, name, description, price, categoryId → categories.id)
reviews     (id, productId → products.id, userId → users.id, rating, comment)
```

Las tablas se crean automáticamente al arrancar la API si no existen.

---

## Puesta en marcha

### Requisitos previos
- Docker y Docker Compose

### 1. Variables de entorno

Crea el archivo `setup-environment/.env` (toma como base `api/.env.example`):

```env
MYSQL_ROOT_PASSWORD=secret_root_password
MYSQL_DATABASE=mydatabase
MYSQL_USER=myuser
MYSQL_PASSWORD=mypassword
```

### 2. Arrancar los servicios

```bash
cd setup-environment
docker-compose up --build -d
```

### 3. Verificar estado

```bash
docker-compose ps
docker-compose logs -f python   # logs de la API
docker-compose logs -f app      # logs de Streamlit
```

### 4. Acceder a los servicios

| Servicio | URL |
|----------|-----|
| API | http://localhost:8000 |
| Documentación Swagger | http://localhost:8000/docs |
| Aplicación Streamlit | http://localhost |

### 5. Cargar datos de ejemplo (opcional)

```bash
bash api/create_data.sh
```

---

## Aplicación web (Streamlit)

La interfaz en `app/main.py` permite gestionar todas las entidades desde el navegador:

- **Categorías** — CRUD completo, árbol jerárquico con indentación visual, selector de categoría padre
- **Productos** — CRUD con búsqueda por nombre, filtro por categoría y paginación
- **Usuarios** — CRUD completo
- **Reseñas** — CRUD con filtros por producto y usuario, paginación y slider de puntuación

---

## Comandos útiles

```bash
# Parar servicios
docker-compose down

# Parar y borrar volúmenes (elimina los datos de MySQL)
docker-compose down -v

# Reiniciar solo la API
docker-compose restart python

# Entrar al contenedor de la API
docker exec -it $(docker-compose ps -q python) /bin/sh

# Acceder a MySQL
docker exec -it mysql mysql -u root -p
```

---

## Dependencias principales

**API** (`requirements.txt`):
- `fastapi` — framework web
- `uvicorn` — servidor ASGI
- `mysql-connector-python` — driver MySQL
- `pydantic` — validación de datos
- `python-dotenv` — carga de variables de entorno

**App** (`requirements.app.txt`):
- `streamlit` — interfaz web
- `requests` — cliente HTTP

