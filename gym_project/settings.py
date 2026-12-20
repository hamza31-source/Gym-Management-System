"""Django settings for the Gym Management System.

Local development uses SQL Server (SSMS). Hosted deployments set DATABASE_URL
and use PostgreSQL instead.
"""
import os
from pathlib import Path

import dj_database_url

BASE_DIR = Path(__file__).resolve().parent.parent

# ---------------------------------------------------------------------------
# Basic settings
#   Production: set DJANGO_SECRET_KEY and DJANGO_DEBUG=0 in the host's environment.
# ---------------------------------------------------------------------------
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "dev-only-change-me")
DEBUG = os.environ.get("DJANGO_DEBUG", "1") == "1"

ALLOWED_HOSTS = ["localhost", "127.0.0.1"]
# Extra hosts, comma separated (e.g. "gym-app.onrender.com")
ALLOWED_HOSTS += [h.strip() for h in os.environ.get("DJANGO_ALLOWED_HOSTS", "").split(",") if h.strip()]
# Render sets RENDER_EXTERNAL_HOSTNAME automatically (e.g. gym-management.onrender.com)
if os.environ.get("RENDER_EXTERNAL_HOSTNAME"):
    ALLOWED_HOSTS.append(os.environ["RENDER_EXTERNAL_HOSTNAME"])
CSRF_TRUSTED_ORIGINS = [
    f"https://{h}" for h in ALLOWED_HOSTS if h not in ("localhost", "127.0.0.1")
]

INSTALLED_APPS = [
    "django.contrib.contenttypes",
    "django.contrib.auth",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "gym",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",  # serves static files in production
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "gym_project.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "gym_project.wsgi.application"

# ---------------------------------------------------------------------------
# Database
#   1. DATABASE_URL set (hosted deployment): PostgreSQL.
#   2. GYM_DB=sqlite: local SQLite, for quick tests without SQL Server.
#   3. Default: SQL Server (SSMS) via mssql-django + pyodbc.
#      GYM_DB_HOST   -> SQL Server instance (default: localhost\SQLEXPRESS)
#      GYM_DB_NAME   -> database name (default: GymDB)
#      GYM_DB_DRIVER -> ODBC driver (default: ODBC Driver 18 for SQL Server)
# ---------------------------------------------------------------------------
if os.environ.get("DATABASE_URL"):
    DATABASES = {
        "default": dj_database_url.config(
            env="DATABASE_URL", conn_max_age=600, ssl_require=False
        )
    }
elif os.environ.get("GYM_DB") == "sqlite":
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "mssql",
            "NAME": os.environ.get("GYM_DB_NAME", "GymDB"),
            "HOST": os.environ.get("GYM_DB_HOST", r"localhost\SQLEXPRESS"),
            "OPTIONS": {
                "driver": os.environ.get("GYM_DB_DRIVER", "ODBC Driver 18 for SQL Server"),
                # Connects with the Windows login (the same login you use in SSMS)
                "extra_params": "Trusted_Connection=yes;TrustServerCertificate=yes;",
            },
        }
    }

DEFAULT_AUTO_FIELD = "django.db.models.AutoField"

AUTH_PASSWORD_VALIDATORS = []

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Karachi"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "whitenoise.storage.CompressedStaticFilesStorage"},
}
DEFAULT_CHARSET = "utf-8"

# HTTPS-only settings for the hosted deployment (set DJANGO_SECURE=1 there)
if os.environ.get("DJANGO_SECURE") == "1":
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SECURE_SSL_REDIRECT = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = 3600  # start with 1 hour; raise it once HTTPS is confirmed working
