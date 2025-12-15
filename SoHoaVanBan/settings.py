from pathlib import Path
import os
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = os.getenv("DJANGO_SECRET_KEY", "supersecretkey")

GENAI_KEY = "AIzaSyCoA2E-i1mECzUA0MQfQPbiQPuaofi3cLM"

DEBUG = True
ALLOWED_HOSTS = ["*"]

INSTALLED_APPS = [
    # Chỉ giữ những app cần thiết cho API
    "django.contrib.auth",
    "django.contrib.sessions",
    "django.contrib.contenttypes",

    "rest_framework",
    "corsheaders",   # để bật CORS cho API
    "api",
]

MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",  # đặt ở đầu
    "django.middleware.security.SecurityMiddleware",
    "django.middleware.common.CommonMiddleware",

    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
]

CORS_ALLOW_CREDENTIALS = True

CORS_ALLOWED_ORIGINS = [
    "http://localhost:5173",  # Vue frontend
]

ROOT_URLCONF = "SoHoaVanBan.urls"

REST_FRAMEWORK = {
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.AllowAny"
    ],
    "DEFAULT_AUTHENTICATION_CLASSES": [
        #"api.auth.JWTAuthentication",
    ],
    "DEFAULT_RENDERER_CLASSES": [
        "rest_framework.renderers.JSONRenderer",  # chỉ trả JSON
    ],
    "DATETIME_FORMAT": "%Y-%m-%d %H:%M:%S",
}

WSGI_APPLICATION = "SoHoaVanBan.wsgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.getenv("POSTGRES_DB", "sohoa_vanban"),
        "USER": os.getenv("POSTGRES_USER", "postgres"),
        "PASSWORD": os.getenv("POSTGRES_PASSWORD", "123456"),
        "HOST": os.getenv("POSTGRES_HOST", "localhost"),
        "PORT": os.getenv("POSTGRES_PORT", "5432"),
    }
}

JWT_SECRET = os.getenv("JWT_SECRET", "supersecretkey")

LANGUAGE_CODE = "vi"
TIME_ZONE = "Asia/Ho_Chi_Minh"

USE_I18N = True
USE_TZ = True

MEDIA_URL = "/media/"
MEDIA_ROOT = os.path.join(BASE_DIR, "media")

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
