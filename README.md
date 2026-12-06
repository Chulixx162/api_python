# API REST de Gestión Académica

API REST desarrollada con **Python**, **Django**, **Django REST Framework (DRF)**, **PostgreSQL** y **Docker** para administrar profesores, aprendices, modalidades de formación, cursos, inscripciones, calificaciones y cálculo de rendimiento académico.

---

## Tabla de contenido

1. [Arquitectura y tecnologías](#1-arquitectura-y-tecnologías)
2. [Requisitos previos](#2-requisitos-previos)
3. [Configuración de variables de entorno (`.env`)](#3-configuración-de-variables-de-entorno-env)
4. [Instalación y ejecución](#4-instalación-y-ejecución)
   - [Opción A: Con Docker Compose (recomendada)](#opción-a-con-docker-compose-recomendada)
   - [Opción B: Entorno local con `venv` + PostgreSQL](#opción-b-entorno-local-con-venv--postgresql)
5. [Modelo de datos y reglas de negocio](#5-modelo-de-datos-y-reglas-de-negocio)
6. [Funcionalidades de la API](#6-funcionalidades-de-la-api)
7. [Endpoints disponibles y ejemplos de uso](#7-endpoints-disponibles-y-ejemplos-de-uso)
8. [Documentación interactiva (Swagger / ReDoc)](#8-documentación-interactiva-swagger--redoc)
9. [Pruebas automatizadas](#9-pruebas-automatizadas)
10. [Estructura del proyecto y flujo Git](#10-estructura-del-proyecto-y-flujo-git)

---

## 1. Arquitectura y tecnologías

- **Lenguaje:** Python 3.13
- **Framework Web / API:** Django 6.1 + Django REST Framework 3.18
- **Base de datos:** PostgreSQL 16 (gestionada vía Django ORM y migraciones)
- **Documentación OpenAPI:** `drf-spectacular` (Swagger UI y ReDoc)
- **Contenedores:** Docker y Docker Compose (`api_django_web` + `postgres_api_django`)

---

## 2. Requisitos previos

Dependiendo de cómo ejecutes el proyecto:

- **Para Opción A (Docker Compose):**
  - **Docker** y **Docker Compose** (Docker Desktop en Windows/macOS, o Docker Engine + `docker compose` en Linux).
  - **Git** (opcional, para clonar y gestionar ramas).
- **Para Opción B (Local sin contenedor para Django):**
  - **Python 3.10 o superior** (en Ubuntu/Debian instala también `python3-venv`).
  - **PostgreSQL 16** (en contenedor Docker o instalado localmente).

Verifica tus herramientas:

**Windows (PowerShell):**
```powershell
docker --version
docker compose version
python --version
```

**Linux / macOS (bash/zsh):**
```sh
docker --version
docker compose version
python3 --version
```

---

## 3. Configuración de variables de entorno (`.env`)

Crea tu archivo `.env` a partir de la plantilla `.env.example` en la raíz del proyecto:

**Windows (PowerShell):**
```powershell
Copy-Item .env.example .env
```

**Linux / macOS:**
```sh
cp .env.example .env
```

Edita `.env` con tus valores:

```env
SECRET_KEY=cambia-esta-clave-secreta-en-produccion
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost

DB_NAME=api_django_db
DB_USER=api_user
DB_PASSWORD=tu_password_segura
DB_HOST=localhost
DB_PORT=5433

# Variables para el contenedor PostgreSQL
POSTGRES_DB=api_django_db
POSTGRES_USER=api_user
POSTGRES_PASSWORD=tu_password_segura
```

> **Nota sobre puertos (`5432` vs `5433`):** `docker-compose.yml` expone PostgreSQL en `${DB_PORT:-5433}:5432`. Si ya tienes otro PostgreSQL corriendo localmente en el puerto `5432`, usar `DB_PORT=5433` evita conflictos. Dentro de la red interna de Docker, el servicio `web` se conecta automáticamente a `db:5432` sin necesidad de cambiar tu `.env`.

---

## 4. Instalación y ejecución

### Opción A: Con Docker Compose (recomendada)

Esta opción levanta tanto la base de datos (`postgres_api_django`) como la API (`api_django_web`) y ejecuta las migraciones automáticamente al iniciar.

1. **Construir e iniciar los contenedores (Windows, Linux y macOS):**
   ```sh
   docker compose up -d --build
   ```

2. **Verificar que ambos contenedores estén activos:**
   ```sh
   docker compose ps
   ```

3. **Crear un superusuario para acceder a `/admin/` (opcional):**
   ```sh
   docker compose exec web python manage.py createsuperuser
   ```

4. **Comandos útiles de Docker Compose:**
   ```sh
   # Ver logs en tiempo real
   docker compose logs -f

   # Detener los contenedores (conserva los datos en el volumen)
   docker compose down

   # Reconstruir tras cambios en requirements.txt o Dockerfile
   docker compose up -d --build
   ```

La API quedará disponible en `http://127.0.0.1:8000/`.

---

### Opción B: Entorno local con `venv` + PostgreSQL

Si prefieres ejecutar Django directamente en tu máquina y usar Docker (o una instalación local) solo para PostgreSQL:

1. **Crear y activar el entorno virtual:**

   **Windows (PowerShell):**
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
   *(Si PowerShell bloquea la activación, ejecuta una vez: `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`).*

   **Linux (Ubuntu/Debian/Arch) / macOS:**
   ```sh
   # En Ubuntu/Debian, asegúrate de tener python3-venv:
   # sudo apt update && sudo apt install -y python3-venv

   python3 -m venv .venv
   source .venv/bin/activate
   ```

2. **Instalar dependencias:**
   ```sh
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

3. **Levantar solo la base de datos PostgreSQL en Docker (si no usas Postgres local):**
   ```sh
   docker compose up -d db
   ```
   *(Si usas un PostgreSQL local en el puerto `5432`, ajusta `DB_PORT=5432` en `.env`. En Linux, si deseas detener un PostgreSQL local que ocupe el puerto: `sudo systemctl stop postgresql`; en Windows hazlo desde `services.msc`).*

4. **Aplicar migraciones y arrancar el servidor:**
   ```sh
   python manage.py migrate
   python manage.py createsuperuser   # opcional
   python manage.py runserver
   ```

---

## 5. Modelo de datos y reglas de negocio

Todas las tablas se gestionan mediante **Django ORM** y migraciones individuales en `api/migrations/`:

| Entidad | Descripción y campos principales | Reglas / Restricciones |
| :--- | :--- | :--- |
| **`Profesor`** | Hereda de `PersonaBase` (`nombre`, `documento`, `edad`) + `profesion`, `codigo`, `especialidad`. | `documento` y `codigo` únicos; `edad` entre `0` y `120`. |
| **`Aprendiz`** | Hereda de `PersonaBase` + `correo`, `telefono`, `direccion`. | `documento` y `correo` únicos; `edad` entre `0` y `120`; formato válido de teléfono y correo. |
| **`Modalidad`** | `tipo` (`Formación Titulada` / `Formación Complementaria`), `nivel`, `certificacion`. | Protegida ante borrado físico si tiene cursos (`PROTECT`). |
| **`Curso`** | `codigo`, `nombre`, `descripcion`, `duracion_horas`, `modalidad`, `profesor_responsable`. | `codigo` único; `duracion_horas >= 1`; `profesor_responsable` opcional. |
| **`Inscripcion`** | Relación muchos a muchos entre `Aprendiz` y `Curso`, con `fecha` y `estado` (`Activa`, `Completada`, `Cancelada`). | Un aprendiz solo puede tener una inscripción **activa** por curso (`unique_inscripcion_aprendiz_curso`). |
| **`Calificacion`** | `inscripcion`, `nota`, `observacion`, `creado_en`. | `nota` decimal entre `0.00` y `5.00`. |

### Cálculo de rendimiento académico
- Se requieren **mínimo 3 calificaciones activas** por inscripción para calcular el promedio (redondeado a 2 decimales).
- Si tiene menos de 3 notas, el estado es `Pendiente (X/3 notas)` y `promedio` es `null`.
- Con 3 o más notas: `Aprobado` si `promedio >= 3.00`, o `Reprobado` si `promedio < 3.00`.

---

## 6. Funcionalidades de la API

### Soft Delete (borrado lógico)
- Ningún `DELETE` elimina filas físicamente de PostgreSQL ni borra registros relacionados en cascada.
- Al eliminar un registro, se marca `activo = False` y se guarda la fecha en `eliminado_en`.
- Todas las consultas de la API (`GET`) filtran automáticamente `activo = True`.
- Para reactivar un registro desactivado, usa `POST /api/<recurso>/{id}/restaurar/` o la acción **Restaurar registros seleccionados** en `/admin/`.

### Paginación
- Los listados devuelven resultados paginados con **`20` elementos por página** (`PageNumberPagination`: campos `count`, `next`, `previous`, `results`).

### Throttling (Rate Limiting)
Para proteger la base de datos frente a ráfagas excesivas desde un mismo cliente:
- **Usuarios anónimos:** máximo **`60` peticiones por minuto** por IP (`AnonRateThrottle`).
- **Usuarios autenticados:** máximo **`200` peticiones por minuto** (`UserRateThrottle`).
- Al superar el límite, la API responde **`429 Too Many Requests`**.

---

## 7. Endpoints disponibles y ejemplos de uso

| Método | Endpoint | Descripción |
| :--- | :--- | :--- |
| `GET` | `/api/health/` | Verifica el estado de la API |
| `GET` / `POST` | `/api/profesores/` | Lista o crea profesores |
| `GET` / `PUT` / `PATCH` / `DELETE` | `/api/profesores/{id}/` | Consulta, actualiza o desactiva un profesor |
| `POST` | `/api/profesores/{id}/restaurar/` | Restaura un profesor desactivado *(disponible en todos los recursos)* |
| `GET` / `POST` | `/api/aprendices/` | Lista o crea aprendices |
| `GET` / `PUT` / `PATCH` / `DELETE` | `/api/aprendices/{id}/` | Consulta, actualiza o desactiva un aprendiz |
| `GET` / `POST` | `/api/modalidades/` | Lista o crea modalidades |
| `GET` / `PUT` / `PATCH` / `DELETE` | `/api/modalidades/{id}/` | Consulta, actualiza o desactiva una modalidad |
| `GET` / `POST` | `/api/cursos/` | Lista o crea cursos |
| `GET` / `PUT` / `PATCH` / `DELETE` | `/api/cursos/{id}/` | Consulta, actualiza o desactiva un curso |
| `GET` / `POST` | `/api/inscripciones/` | Lista o crea inscripciones |
| `GET` / `PUT` / `PATCH` / `DELETE` | `/api/inscripciones/{id}/` | Consulta, actualiza o desactiva una inscripción |
| `GET` | `/api/inscripciones/{id}/rendimiento/` | Promedio y estado de aprobación de una inscripción |
| `GET` / `POST` | `/api/calificaciones/` | Lista o registra calificaciones |
| `GET` / `PUT` / `PATCH` / `DELETE` | `/api/calificaciones/{id}/` | Consulta, actualiza o desactiva una calificación |
| `GET` | `/api/rendimiento/` | Informe de rendimiento de todas las inscripciones activas |

### Ejemplos rápidos

#### 1. Verificar estado (`GET /api/health/`)

**Linux / macOS:**
```sh
curl http://127.0.0.1:8000/api/health/
```

**Windows (PowerShell):**
```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/health/"
```

#### 2. Crear un profesor (`POST /api/profesores/`)

**Linux / macOS:**
```sh
curl -X POST http://127.0.0.1:8000/api/profesores/ \
  -H "Content-Type: application/json" \
  -d '{"nombre":"Carlos Julio","documento":"1001","edad":35,"profesion":"Ingeniero","codigo":"PROF-01","especialidad":"Python"}'
```

**Windows (PowerShell):**
```powershell
$body = [System.Text.Encoding]::UTF8.GetBytes('{"nombre":"Carlos Julio","documento":"1001","edad":35,"profesion":"Ingeniero","codigo":"PROF-01","especialidad":"Python"}')
Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/profesores/" -Method Post -ContentType "application/json; charset=utf-8" -Body $body
```

#### 3. Desactivar (Soft Delete) y restaurar (`DELETE` / `POST`)

**Linux / macOS:**
```sh
curl -X DELETE http://127.0.0.1:8000/api/profesores/1/
curl -X POST http://127.0.0.1:8000/api/profesores/1/restaurar/
```

**Windows (PowerShell):**
```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/profesores/1/" -Method Delete
Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/profesores/1/restaurar/" -Method Post
```

---

## 8. Documentación interactiva (Swagger / ReDoc)

Con el servidor iniciado, puedes explorar y probar todos los endpoints desde el navegador:

- **Swagger UI:** `http://127.0.0.1:8000/api/docs/`
- **ReDoc:** `http://127.0.0.1:8000/api/redoc/`
- **Esquema OpenAPI (YAML/JSON):** `http://127.0.0.1:8000/api/schema/`
- **Panel de administración Django:** `http://127.0.0.1:8000/admin/`

---

## 9. Pruebas automatizadas

La suite en [api/tests.py](api/tests.py) incluye **8 pruebas** que validan: `health_check`, flujo completo de inscripción/calificaciones/rendimiento, validación de notas (`0.00–5.00`), disponibilidad de Swagger/OpenAPI, paginación, throttling (`429`), soft delete (conservando relaciones) y restauración de registros.

**Con Docker Compose (Windows, Linux y macOS):**
```sh
docker compose exec web python manage.py test
```

**En entorno local (con `.venv` activado):**
```sh
python manage.py test
```

---

## 10. Estructura del proyecto y flujo Git

```text
api_python/
├── api/
│   ├── migrations/              # Migraciones ORM individuales por modelo (0001 a 0009)
│   ├── __init__.py
│   ├── admin.py                 # Panel Admin con soporte para ver y restaurar inactivos
│   ├── apps.py
│   ├── models.py                # SoftDeleteModel, PersonaBase y entidades académicas
│   ├── serializers.py           # Serializers, validaciones y cálculo de rendimiento
│   ├── tests.py                 # Suite de 8 pruebas automatizadas
│   ├── urls.py                  # Rutas de la API
│   └── views.py                 # ViewSets con Soft Delete, restauración y rendimiento
├── config/
│   ├── __init__.py
│   ├── asgi.py
│   ├── settings.py              # PostgreSQL, DRF (throttling/paginación) y drf-spectacular
│   ├── urls.py                  # /admin/, /api/, /api/docs/, /api/redoc/, /api/schema/
│   └── wsgi.py
├── .dockerignore
├── .env.example
├── .gitignore
├── docker-compose.yml
├── Dockerfile
├── manage.py
├── README.md
└── requirements.txt
```

### Flujo de ramas
El repositorio trabaja con 3 ramas principales:
- `develop`: desarrollo e integración de nuevas funcionalidades.
- `QA`: validación y pruebas previas a producción (recibe Pull Requests desde `develop`).
- `main`: versión estable lista para entrega/producción (recibe Pull Requests desde `QA`).
