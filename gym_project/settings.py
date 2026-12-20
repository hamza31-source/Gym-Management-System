"""Django settings for the Gym Management System (SQL Server backend)."""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# ---------------------------------------------------------------------------
# Basic settings (development only - change SECRET_KEY before any deployment)
# ---------------------------------------------------------------------------
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "dev-only-change-me")
DEBUG = os.environ.get("DJANGO_DEBUG", "1") == "1"
ALLOWED_HOSTS = ["localhost", "127.0.0.1"]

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
#   Default: SQL Server (SSMS wala database) via mssql-django + pyodbc.
#   You can change these with environment variables:
#     GYM_DB_HOST   -> SQL Server instance (default: localhost\SQLEXPRESS)
#     GYM_DB_NAME   -> database name (default: GymDB)
#     GYM_DB_DRIVER -> ODBC driver (default: ODBC Driver 18 for SQL Server)
#   For testing without SQL Server: GYM_DB=sqlite
# ---------------------------------------------------------------------------
if os.environ.get("GYM_DB") == "sqlite":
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
DEFAULT_CHARSET = "utf-8"
