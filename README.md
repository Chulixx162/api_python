# Guía Paso a Paso: API Básica en Python con Django y PostgreSQL

Esta guía explica cómo crear desde cero una API REST básica utilizando **Python**, **Django**, **Django REST Framework (DRF)** y **PostgreSQL**.

---

## 1\. Requisitos previos e instalación de Python

Antes de comenzar, asegúrate de tener instalado:

- **Python 3.10 o superior**: verifica con `python --version` (o `python3 --version` en Ubuntu)  
- **PostgreSQL** (incluye `psql` o pgAdmin) **o Docker**: verifica con `psql --version` o `docker --version`  
- **Git** (opcional, para control de versiones)

Si aún no tienes Python o el soporte para entornos virtuales (`venv`), instálalo según tu sistema operativo:

### Windows

1. **Con `winget` (recomendado, desde PowerShell):**

   ```powershell

   winget install Python.Python.3.12

   ```

   *(Cierra y vuelve a abrir PowerShell después de instalar para que se actualice el `PATH`).*

2. **Instalador oficial:** Descarga el instalador desde [python.org/downloads](https://www.python.org/downloads/) y asegúrate de marcar la casilla **"Add python.exe to PATH"** antes de pulsar *Install Now*.

> **Nota (`venv` en Windows):** El módulo `venv` viene incluido por defecto con la instalación oficial de Python en Windows.

Verifica la instalación:

```powershell
python --version
```

&nbsp;

### Ubuntu (y derivados basados en Debian)

En Ubuntu, el módulo `venv` se distribuye en un paquete separado (`python3-venv`) que es obligatorio instalar para poder crear entornos virtuales:

```sh
sudo apt update
sudo apt install -y python3 python3-pip python3-venv
```

Verifica la instalación:

```sh
python3 --version
```

### CachyOS (y derivados basados en Arch Linux)

En CachyOS / Arch Linux, el módulo `venv` ya viene incluido dentro del paquete principal `python`:

```sh
sudo pacman -Syu python python-pip
```

Verifica la instalación:

```sh
python --version
```

---

## 2\. Crear la carpeta del proyecto y el entorno virtual

Abre una terminal (PowerShell en Windows o bash/zsh en Linux/macOS):

```powershell
# 1. Crear la carpeta del proyecto e ingresar a ella
mkdir mi_api_django
cd mi_api_django

# 2. Crear el entorno virtual
# En Windows / CachyOS:
python -m venv venv
# En Ubuntu:
# python3 -m venv venv

# 3. Activar el entorno virtual
# En Windows (PowerShell):
.\venv\Scripts\Activate.ps1
# En Linux (Ubuntu / CachyOS) / macOS:
# source venv/bin/activate
```

&nbsp;

> **Nota (Windows PowerShell):** Si aparece un error de política de ejecución al activar `venv`, ejecuta primero:

> ```powershell
> Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
> ```

---

## 3\. Instalar dependencias

Con el entorno virtual activado, instala Django, Django REST Framework, el conector de PostgreSQL (`psycopg`) y `python-dotenv` para manejar variables de entorno:

```powershell
pip install --upgrade pip
pip install django djangorestframework psycopg[binary] python-dotenv
```

&nbsp;

Guarda las dependencias en un archivo `requirements.txt`:

```powershell
pip freeze > requirements.txt
```

&nbsp;

---

## 4\. Configurar variables de entorno (`.env.example` y `.env`)

1. Crea una plantilla `.env.example` en la raíz del proyecto (junto a `manage.py`) para documentar las variables requeridas sin incluir credenciales reales en Git:

```env
SECRET_KEY=cambia-esta-clave-secreta-en-produccion
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost

DB_NAME=api_django_db
DB_USER=api_user
DB_PASSWORD=tu_password_segura
DB_HOST=localhost
DB_PORT=5432

# Variables para el contenedor Docker de PostgreSQL (--env-file .env)
POSTGRES_DB=api_django_db
POSTGRES_USER=api_user
POSTGRES_PASSWORD=tu_password_segura
```

&nbsp;

2. A partir de esa plantilla, crea tu archivo `.env` (que sí está excluido en `.gitignore`) con los valores reales de tu entorno:

```sh
# En Linux / macOS / Git Bash:
cp .env.example .env
# En Windows (PowerShell):
# Copy-Item .env.example .env
```

---

## 5\. Crear la base de datos en PostgreSQL

Puedes levantar PostgreSQL usando **Docker** (Opción A) o conectarte a una **instalación local** (Opción B).

### Opción A: Crear un contenedor Docker con PostgreSQL

1. Asegúrate de que las credenciales en `.env` (`DB_NAME`, `DB_USER`, `DB_PASSWORD`) coincidan exactamente con las que pasarás al contenedor (`POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`).

> **Nota (puerto `5432` ocupado):** Si tienes PostgreSQL instalado localmente en Ubuntu/Linux y ya está usando el puerto `5432`, detén el servicio local antes de iniciar el contenedor para evitar conflictos de conexión o autenticación:

```sh
sudo systemctl stop postgresql
```

2. Si ya existe un contenedor previo llamado `postgres_api_django` y deseas recrearlo, elimínalo primero:

```sh
docker rm -f postgres_api_django
# Opcional (solo si también quieres borrar los datos guardados y empezar de cero):
# docker volume rm postgres_api_data
```

3. Ejecuta el siguiente comando para crear e iniciar el contenedor con la base de datos, el usuario y el puerto (`5432`) configurados para este proyecto:

**En Linux / macOS / Git Bash:**

```sh
docker run -d \
  --name postgres_api_django \
  -e POSTGRES_DB=api_django_db \
  -e POSTGRES_USER=api_user \
  -e POSTGRES_PASSWORD=tu_password_segura \
  -p 5432:5432 \
  -v postgres_api_data:/var/lib/postgresql/data \
  postgres:16
```

**En Windows (PowerShell):**

```powershell
docker run -d `
  --name postgres_api_django `
  -e POSTGRES_DB=api_django_db `
  -e POSTGRES_USER=api_user `
  -e POSTGRES_PASSWORD=tu_password_segura `
  -p 5432:5432 `
  -v postgres_api_data:/var/lib/postgresql/data `
  postgres:16
```

&nbsp;

**Si prefieres tomar las credenciales directamente desde tu `.env`** (funciona igual en Linux, macOS y PowerShell):

```sh
docker run -d \
  --name postgres_api_django \
  --env-file .env \
  -p 5432:5432 \
  -v postgres_api_data:/var/lib/postgresql/data \
  postgres:16
```

Comandos útiles para gestionar el contenedor:

```sh
# Verificar que está corriendo
docker ps

# Detener o volver a iniciar el contenedor
docker stop postgres_api_django
docker start postgres_api_django

# Eliminar el contenedor (si está corriendo, -f lo detiene y lo elimina)
docker rm -f postgres_api_django

# Conectarse a la consola psql dentro del contenedor (opcional)
docker exec -it postgres_api_django psql -U api_user -d api_django_db
```

#### ¿Qué pasa si falla la creación del contenedor?

Si al ejecutar `docker run` aparece el error `failed to bind host port ... 5432/tcp: address already in use`:

- Significa que el puerto `5432` ya está ocupado por otro PostgreSQL (local en Ubuntu/Windows o en otro contenedor).  
- Ten en cuenta que Docker **sí alcanza a crear el contenedor en estado detenido**; si vuelves a ejecutar `docker run` sin eliminarlo, fallará indicando que el nombre `postgres_api_django` ya está en uso.

Puedes resolverlo de dos maneras:

1. **Liberar el puerto `5432` e iniciar el contenedor ya creado:**

```sh
sudo systemctl stop postgresql
docker start postgres_api_django
```

   *(En Windows, detén el servicio de PostgreSQL desde `services.msc` si está activo).*

2. **Usar otro puerto en tu máquina (ej. `5433`) sin detener tu otro PostgreSQL (usando `.env`):**

   **En Linux / macOS / Git Bash:**

```sh
docker rm -f postgres_api_django
docker run -d \
  --name postgres_api_django \
  --env-file .env \
  -p 5433:5432 \
  -v postgres_api_data:/var/lib/postgresql/data \
  postgres:16
```

   **En Windows (PowerShell):**

   ```powershell

   Get-Content .env | Where-Object { $_ -match '=' -and $_ -notmatch '^#' } | ForEach-Object { $k, $v = $_ -split '=', 2; [Environment]::SetEnvironmentVariable($k.Trim(), $v.Trim(), "Process") }

   

   docker rm -f postgres_api_django

   

   docker run -d `

     --name postgres_api_django `

     -e POSTGRES_DB="$env:DB_NAME" `

     -e POSTGRES_USER="$env:DB_USER" `

     -e POSTGRES_PASSWORD="$env:DB_PASSWORD" `

     -p 5433:5432 `

     -v postgres_api_data:/var/lib/postgresql/data `

     postgres:16

   ```

   **En Windows (CMD / Símbolo del sistema):** En CMD se utiliza el acento circunflejo (`^`) para los saltos de línea y el bucle `for /f` carga las variables del archivo `.env`:

   ```cmd

   for /f "usebackq tokens=1,2 delims==" %A in (".env") do set %A=%B

   

   docker rm -f postgres_api_django

   

   docker run -d ^

     --name postgres_api_django ^

     -e POSTGRES_DB="%DB_NAME%" ^

     -e POSTGRES_USER="%DB_USER%" ^

     -e POSTGRES_PASSWORD="%DB_PASSWORD%" ^

     -p 5433:5432 ^

     -v postgres_api_data:/var/lib/postgresql/data ^

     postgres:16

   ```

   Y actualiza `DB_PORT=5433` en tu archivo `.env`.

### Opción B: PostgreSQL instalado localmente

Conéctate a PostgreSQL usando `psql` (o desde **pgAdmin**):

```powershell
psql -U postgres
```

&nbsp;

Dentro de la consola de PostgreSQL, crea la base de datos y un usuario dedicado:

```sql
CREATE DATABASE api_django_db;
CREATE USER api_user WITH PASSWORD 'tu_password_segura';
ALTER ROLE api_user SET client_encoding TO 'utf8';
ALTER ROLE api_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE api_user SET timezone TO 'UTC';
GRANT ALL PRIVILEGES ON DATABASE api_django_db TO api_user;

-- En PostgreSQL 15+, otorga permisos sobre el esquema public:
\c api_django_db
GRANT ALL ON SCHEMA public TO api_user;
\q
```

---

## 6\. Crear el proyecto Django y la aplicación

Crea el proyecto base llamado `config` en el directorio actual (`.` evita crear una carpeta duplicada) y una app llamada `api`:

```powershell
django-admin startproject config .
python manage.py startapp api
```

&nbsp;

La estructura resultante será:

```
mi_api_django/
├── api/
│   ├── migrations/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── serializers.py   (lo crearemos)
│   ├── tests.py
│   ├── urls.py          (lo crearemos)
│   └── views.py
├── config/
│   ├── __init__.py
│   ├── asgi.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── .env                 (ya creado)
├── .env.example
├── .gitignore
├── manage.py
└── requirements.txt
```

---

## 7\. Configurar `config/settings.py`

Edita `config/settings.py` para cargar `.env`, registrar `rest_framework` y `api`, y conectar PostgreSQL:

```py
import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

SECRET_KEY = os.getenv("SECRET_KEY", "django-insecure-clave-temporal")
DEBUG = os.getenv("DEBUG", "True").lower() == "true"
ALLOWED_HOSTS = os.getenv("ALLOWED_HOSTS", "127.0.0.1,localhost").split(",")

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # Terceros
    "rest_framework",
    # Apps locales
    "api",
]

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.getenv("DB_NAME", "api_django_db"),
        "USER": os.getenv("DB_USER", "api_user"),
        "PASSWORD": os.getenv("DB_PASSWORD", "tu_password_segura"),
        "HOST": os.getenv("DB_HOST", "localhost"),
        "PORT": os.getenv("DB_PORT", "5432"),
    }
}
```

---

## 8\. Crear el Modelo, Serializer, Vista y Rutas

### 8.1 Modelo (`api/models.py`)

Define un modelo de ejemplo, por ejemplo `Producto`:

```py
from django.db import models


class Producto(models.Model):
    nombre = models.CharField(max_length=120)
    descripcion = models.TextField(blank=True, default="")
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    activo = models.BooleanField(default=True)
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-creado_en"]

    def __str__(self):
        return self.nombre
```

### 8.2 Serializer (`api/serializers.py`)

Crea el archivo `api/serializers.py` para convertir el modelo a JSON y validar datos de entrada:

```py
from rest_framework import serializers
from .models import Producto


class ProductoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Producto
        fields = ["id", "nombre", "descripcion", "precio", "activo", "creado_en"]
        read_only_fields = ["id", "creado_en"]
```

### 8.3 Vistas (`api/views.py`)

Usa `ModelViewSet` para obtener automáticamente las operaciones CRUD (`GET`, `POST`, `PUT`, `PATCH`, `DELETE`):

```py
from rest_framework import viewsets
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Producto
from .serializers import ProductoSerializer


@api_view(["GET"])
def health_check(request):
    return Response({"status": "ok", "mensaje": "API Django + PostgreSQL funcionando"})


class ProductoViewSet(viewsets.ModelViewSet):
    queryset = Producto.objects.all()
    serializer_class = ProductoSerializer
```

### 8.4 Rutas de la app (`api/urls.py`)

Crea `api/urls.py`:

```py
from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import ProductoViewSet, health_check

router = DefaultRouter()
router.register(r"productos", ProductoViewSet, basename="producto")

urlpatterns = [
    path("health/", health_check, name="health-check"),
    path("", include(router.urls)),
]
```

### 8.5 Rutas principales (`config/urls.py`)

Incluye las rutas de `api` bajo el prefijo `/api/`:

```py
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("api.urls")),
]
```

### 8.6 Registrar el modelo en el panel de administración (`api/admin.py`)

Para que la entidad `Producto` sea visible y editable desde `/admin/`, regístrala en `api/admin.py`:

```py
from django.contrib import admin
from .models import Producto


@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ("id", "nombre", "precio", "activo", "creado_en")
    list_filter = ("activo",)
    search_fields = ("nombre", "descripcion")
```

---

## 9\. Ejecutar migraciones y levantar el servidor

Aplica las migraciones en PostgreSQL, crea un superusuario (opcional, para acceder a `/admin/`) e inicia el servidor de desarrollo:

```powershell
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

&nbsp;

El servidor quedará disponible en: `http://127.0.0.1:8000/`

---

## 10\. Probar la API

### Endpoints disponibles

| Método | URL | Descripción |
| :---- | :---- | :---- |
| `GET` | `/api/health/` | Verifica que la API responde |
| `GET` | `/api/productos/` | Lista todos los productos |
| `POST` | `/api/productos/` | Crea un nuevo producto |
| `GET` | `/api/productos/{id}/` | Obtiene un producto por ID |
| `PUT` / `PATCH` | `/api/productos/{id}/` | Actualiza un producto |
| `DELETE` | `/api/productos/{id}/` | Elimina un producto |

### Ejemplos con PowerShell (`Invoke-RestMethod`) o `curl`

**1\. Health check:**

```powershell
curl http://127.0.0.1:8000/api/health/
```

&nbsp;

**2\. Crear un producto (`POST`):**

```powershell
curl -X POST http://127.0.0.1:8000/api/productos/ `
  -H "Content-Type: application/json" `
  -d '{"nombre": "Teclado Mecánico", "descripcion": "Switch rojo", "precio": "79.99", "activo": true}'
```

&nbsp;

**3\. Listar productos (`GET`):**

```powershell
curl http://127.0.0.1:8000/api/productos/
```

&nbsp;

También puedes abrir `http://127.0.0.1:8000/api/productos/` directamente en tu navegador para usar la interfaz interactiva de Django REST Framework.

---

## 11\. Configurar hosts permitidos (`ALLOWED_HOSTS`) para un front-end externo

Si vas a consumir la API desde otro equipo en la red local o desde un servidor externo, debes permitir la IP o dominio de tu API y exponer el servidor en la red:

1. **Actualizar `ALLOWED_HOSTS` en `.env`:** Agrega la IP (o dominio) del equipo donde corre Django, separada por comas y sin espacios. Por ejemplo, si tu API corre en `192.168.1.50`:

   ```env

   ALLOWED_HOSTS=127.0.0.1,localhost,192.168.1.50

   ```

   > *(Solo para pruebas rápidas en desarrollo puedes usar `ALLOWED_HOSTS=*`, pero en producción especifica siempre los hosts exactos).*

2. **Iniciar Django escuchando en todas las interfaces de red (`0.0.0.0`):** Por defecto `runserver` solo acepta conexiones locales (`127.0.0.1`). Para aceptar peticiones desde otro equipo, ejecuta:

```sh
python manage.py runserver 0.0.0.0:8000
```

   Asegúrate también de que el puerto `8000` esté permitido en el firewall del equipo servidor.

3. **Nota sobre CORS (si el front-end corre en un navegador web):** `ALLOWED_HOSTS` valida el host donde corre Django, pero si el front-end está en otro origen (por ejemplo `http://192.168.1.80:5173`), el navegador exigirá cabeceras CORS. Para habilitarlas:

```sh
pip install django-cors-headers
```

   Y en `config/settings.py`:

```py
INSTALLED_APPS = [
    # ...
    "corsheaders",
]

MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.security.SecurityMiddleware",
    # ... resto de middlewares
]

CORS_ALLOWED_ORIGINS = [
    "http://192.168.1.80:5173",
]
```

---

## 12\. Documentación interactiva con Swagger (`drf-spectacular`)

Para generar documentación interactiva con **Swagger UI** (y **ReDoc**) compatible con Django REST Framework:

1. **Instalar `drf-spectacular` (con el entorno virtual activado):**

```sh
pip install drf-spectacular
pip freeze > requirements.txt
```

2. **Configurar `config/settings.py`:** Agrega `"drf_spectacular"` a `INSTALLED_APPS` y configura `REST_FRAMEWORK` y `SPECTACULAR_SETTINGS`:

```py
INSTALLED_APPS = [
    # ...
    "rest_framework",
    "drf_spectacular",
    "api",
]

REST_FRAMEWORK = {
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
}

SPECTACULAR_SETTINGS = {
    "TITLE": "API de Productos",
    "DESCRIPTION": "Documentación interactiva de la API REST con Django y PostgreSQL",
    "VERSION": "1.0.0",
}
```

3. **Agregar las rutas en `config/urls.py`:**

```py
from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularRedocView,
    SpectacularSwaggerView,
)

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("api.urls")),
    # Esquema OpenAPI y documentación
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path("api/redoc/", SpectacularRedocView.as_view(url_name="schema"), name="redoc"),
]
```

4. **Acceder a la documentación:** Con el servidor iniciado (`python manage.py runserver`), abre en tu navegador:

   - **Swagger UI:** `http://127.0.0.1:8000/api/docs/`  
   - **ReDoc:** `http://127.0.0.1:8000/api/redoc/`  
   - **Esquema OpenAPI:** `http://127.0.0.1:8000/api/schema/`

---

## 13\. Resumen de archivos incluidos en esta carpeta

En esta carpeta (`pytthon/`) también se incluye la estructura base lista para usar:

- `requirements.txt`: dependencias del proyecto.  
- `.env.example`: plantilla de variables de entorno.  
- `.gitignore`: archivos excluidos de Git (`venv/`, `.env`, `__pycache__/`).  
- `manage.py`: utilidad de comandos de Django.  
- `config/`: configuración principal del proyecto Django con PostgreSQL.  
- `api/`: aplicación de ejemplo con modelo `Producto`, serializer, vista CRUD y rutas.