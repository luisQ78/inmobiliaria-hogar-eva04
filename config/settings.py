import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = "django-insecure-inmobiliaria-clave-larga-para-firmar-jwt-cambiar-en-produccion-2026"
DEBUG = True
ALLOWED_HOSTS = []

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "rest_framework",
    "drf_spectacular",
    "propiedades",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

# --- Base de datos: MySQL/MariaDB de XAMPP ---
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.mysql",
        "NAME": "inmobiliaria_db",
        "USER": "root",
        "PASSWORD": "",          # XAMPP por defecto no tiene contraseña
        "HOST": "127.0.0.1",
        "PORT": "3306",
        "OPTIONS": {"charset": "utf8mb4"},
    }
}

AUTH_PASSWORD_VALIDATORS = []

LANGUAGE_CODE = "es"
TIME_ZONE = "America/Santiago"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# --- HTTPS (opcional) ---
# Para activar cookies "Secure": definir la variable de entorno USAR_HTTPS=1
# y ejecutar el servidor con:  python manage.py runsslserver
USAR_HTTPS = os.environ.get("USAR_HTTPS", "0") == "1"
COOKIE_SECURE = USAR_HTTPS          # cookies de los tokens JWT
CSRF_COOKIE_SECURE = USAR_HTTPS
SESSION_COOKIE_SECURE = USAR_HTTPS

try:  # servidor HTTPS de desarrollo (pip install -r requirements-https.txt)
    import sslserver  # noqa: F401
    INSTALLED_APPS.append("sslserver")
except ImportError:
    pass

# --- JWT y sesiones ---
JWT_ACCESS_MINUTOS = 15      # duración del Access Token
JWT_REFRESH_DIAS = 7         # duración del Refresh Token y de la sesión
COOKIE_ACCESS = "access_token"
COOKIE_REFRESH = "refresh_token"

# --- API REST (solo JWT, solo JSON) ---
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": ["propiedades.autenticacion.JWTAuthentication"],
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAuthenticated"],
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
}

# --- Swagger / OpenAPI ---
SPECTACULAR_SETTINGS = {
    "TITLE": "API Inmobiliaria Hogar",
    "DESCRIPTION": (
        "API REST de propiedades con autenticación JWT.\n\n"
        "**Cómo probar:** 1) Ejecuta `POST /api/auth/login/` con usuario y contraseña. "
        "2) Copia el valor de `access`. 3) Pulsa **Authorize** y pega solo el token. "
        "4) Ejecuta los endpoints protegidos. Cuando el access expire, usa "
        "`POST /api/auth/refresh/` con el `refresh`."
    ),
    "VERSION": "1.0.0",
    "SERVE_INCLUDE_SCHEMA": False,
    "SWAGGER_UI_SETTINGS": {"persistAuthorization": True},
}
