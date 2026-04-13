# Products and Reviews API (FastAPI + MySQL)

Proyecto de ejemplo: API para gestionar productos (y reviews) con FastAPI y MySQL.

Descripción
- API mínima y modular; la app principal está en `main.py` y las rutas se registran mediante `APIRouter` (sin prefijo que termine en `/`).
- Endpoints relevantes incluidos por defecto:
	- `/` : punto de entrada que devuelve metadatos y enlaces a la documentación.
	- `/health` : health-check ligero (status ok).
	- `/docs` y `/openapi.json` : documentación automática de FastAPI.

Requisitos
- Docker y Docker Compose (para la opción recomendada).
- O bien Python 3.9+ y `virtualenv` si ejecutas localmente.

Estructura relevante
- `main.py` — aplicación FastAPI mínima.
- `setup-environment/docker-compose.yml` — orquesta servicios `mysql` y `python`.
- `setup-environment/Dockerfile` — imagen para el servicio Python (uvicorn).
- `setup-environment/requirements.txt` — dependencias Python.
- `data/mysql-data/` — volumen local para datos MySQL.

Variables de entorno (necesarias)
Crea un archivo `.env` en `setup-environment/` o expórtalas antes de arrancar (ejemplo):

```env
MYSQL_ROOT_PASSWORD=secret_root_password
MYSQL_DATABASE=productos_db
MYSQL_USER=productos_user
MYSQL_PASSWORD=productos_pass
```

## Uso — Opción A: Docker Compose (recomendada)
1. Sitúate en la carpeta `setup-environment`:

```bash
cd setup-environment
```

2. Crea un `.env` con las variables mostradas arriba (o expórtalas). Luego arranca los servicios:

```bash
docker-compose up --build -d
```

3. Verifica el estado y logs:

```bash
docker-compose ps
docker-compose logs -f python
```

4. La API estará disponible en http://localhost:8000 y la documentación automática en http://localhost:8000/docs

5. Acceder a MySQL (dentro del contenedor):

```bash
docker exec -it mysql mysql -u root -p
# ingresa el valor de MYSQL_ROOT_PASSWORD
```

## Uso — Opción B: Ejecución local (virtualenv)
1. Crea y activa un entorno virtual (ejemplo con Python 3.9+):

```bash
python3 -m venv .venv
source .venv/bin/activate
```

2. Instala dependencias:

```bash
pip install -r setup-environment/requirements.txt
```

3. Asegúrate de tener un servidor MySQL accesible y exporta las mismas variables de entorno usadas en Docker.

4. Arranca la aplicación con Uvicorn desde la raíz del repo:

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

## Notas sobre la base de datos
- El servicio `mysql` en `docker-compose.yml` monta `../data/mysql-data:/var/lib/mysql` para persistencia local.
- Si usas Docker, la primera vez MySQL inicializará la base de datos indicada en `MYSQL_DATABASE`.

## Notas sobre rutas y router
- El proyecto registra routers desde `routes/*` en `main.py` sin usar un `prefix` que termine en `/` (evita la aserción de FastAPI).
- El `root` (`/`) está implementado por `routes/base.py` y devuelve enlaces a `docs`, `openapi` y `health`.

Si quieres que implemente comprobaciones de readiness que verifiquen la conexión a la base de datos, lo añado y actualizo el `/health` para devolver 503 si la DB no responde.

## Comandos útiles
- Parar y eliminar contenedores: `docker-compose down`
- Reiniciar un servicio: `docker-compose restart python`
- Entrar al contenedor Python: `docker exec -it <python_container_name> /bin/sh`

