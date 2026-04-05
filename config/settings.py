"""
Nirman AI — Django Settings
Post-construction infrastructure defect detection platform.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

# -----------------------------------------------------------------------
# CORE
# -----------------------------------------------------------------------
SECRET_KEY    = os.getenv("SECRET_KEY", "nirman-ai-insecure-dev-key-change-in-prod")
DEBUG         = os.getenv("DEBUG", "True") == "True"
ALLOWED_HOSTS = os.getenv("ALLOWED_HOSTS", "localhost,127.0.0.1").split(",")

# -----------------------------------------------------------------------
# INSTALLED APPS
# -----------------------------------------------------------------------
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # Third-party
    "rest_framework",
    "rest_framework_simplejwt",
    "corsheaders",
    "django_filters",
    # Nirman AI apps
    "apps.users",
    "apps.inspections",
    "apps.alerts",
    "apps.tasks",
    "apps.ai_engine",
]

# -----------------------------------------------------------------------
# MIDDLEWARE
# -----------------------------------------------------------------------
MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF      = "config.urls"
WSGI_APPLICATION  = "config.wsgi.application"

# -----------------------------------------------------------------------
# TEMPLATES
# -----------------------------------------------------------------------
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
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

# -----------------------------------------------------------------------
# DATABASE — SQLite (swap for PostgreSQL in production)
# -----------------------------------------------------------------------
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

# -----------------------------------------------------------------------
# CUSTOM USER MODEL
# -----------------------------------------------------------------------
AUTH_USER_MODEL = "users.User"

# -----------------------------------------------------------------------
# DRF + JWT
# -----------------------------------------------------------------------
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticated",
    ],
    "DEFAULT_RENDERER_CLASSES": [
        "rest_framework.renderers.JSONRenderer",
    ],
    "DEFAULT_PARSER_CLASSES": [
        "rest_framework.parsers.JSONParser",
        "rest_framework.parsers.MultiPartParser",
        "rest_framework.parsers.FormParser",
    ],
    "DEFAULT_FILTER_BACKENDS": [
        "django_filters.rest_framework.DjangoFilterBackend",
    ],
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 20,
}

from datetime import timedelta
SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME":  timedelta(hours=12),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=7),
    "ROTATE_REFRESH_TOKENS":  True,
    "AUTH_HEADER_TYPES":      ("Bearer",),
}

# -----------------------------------------------------------------------
# CORS
# -----------------------------------------------------------------------
CORS_ALLOWED_ORIGINS = os.getenv(
    "CORS_ALLOWED_ORIGINS", "http://localhost:3000,http://localhost:5173"
).split(",")
CORS_ALLOW_ALL_ORIGINS = DEBUG

# -----------------------------------------------------------------------
# MEDIA (uploaded images)
# -----------------------------------------------------------------------
MEDIA_URL  = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

# -----------------------------------------------------------------------
# STATIC
# -----------------------------------------------------------------------
STATIC_URL  = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# -----------------------------------------------------------------------
# GEMINI API
# -----------------------------------------------------------------------
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

# -----------------------------------------------------------------------
# LOGGING — structured, production-ready
# -----------------------------------------------------------------------
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "verbose": {
            "format": "[{asctime}] {levelname} {name} — {message}",
            "style":  "{",
        },
        "simple": {
            "format": "{levelname} {message}",
            "style":  "{",
        },
    },
    "handlers": {
        "console": {
            "class":     "logging.StreamHandler",
            "formatter": "verbose",
        },
        "file_errors": {
            "class":       "logging.FileHandler",
            "filename":    BASE_DIR / "logs" / "errors.log",
            "level":       "ERROR",
            "formatter":   "verbose",
        },
        "file_ai": {
            "class":       "logging.FileHandler",
            "filename":    BASE_DIR / "logs" / "ai_engine.log",
            "level":       "DEBUG",
            "formatter":   "verbose",
        },
    },
    "loggers": {
        "django": {
            "handlers": ["console"],
            "level":    "INFO",
            "propagate": True,
        },
        "apps.inspections": {
            "handlers": ["console", "file_errors"],
            "level":    "DEBUG",
            "propagate": False,
        },
        "apps.alerts": {
            "handlers": ["console", "file_errors"],
            "level":    "DEBUG",
            "propagate": False,
        },
        "apps.ai_engine": {
            "handlers": ["console", "file_ai", "file_errors"],
            "level":    "DEBUG",
            "propagate": False,
        },
        "apps.tasks": {
            "handlers": ["console", "file_errors"],
            "level":    "DEBUG",
            "propagate": False,
        },
    },
}

# Ensure log directory exists
import os as _os
_os.makedirs(BASE_DIR / "logs", exist_ok=True)

# -----------------------------------------------------------------------
# AUTH VALIDATORS
# -----------------------------------------------------------------------
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE     = "Asia/Kolkata"
USE_I18N      = True
USE_TZ        = True
