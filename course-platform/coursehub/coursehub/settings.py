"""
Django settings for coursehub project.

All secrets and environment-specific values are read from environment
variables (or a local `.env` file via python-decouple). See `.env.example`
in the `course-platform/` folder for the full list.

Docs:
https://docs.djangoproject.com/en/6.0/topics/settings/
https://docs.djangoproject.com/en/6.0/howto/deployment/checklist/
"""

from pathlib import Path

from decouple import Csv, config
from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parent.parent
TEMPLATE_DIR = BASE_DIR / "templates"
LOCAL_CDN = BASE_DIR.parent / "local-cdn"


# ---------------------------------------------------------------------------
# Core security
# ---------------------------------------------------------------------------

# Safe default: DEBUG is OFF unless you explicitly turn it on in .env
DEBUG = config("DEBUG", cast=bool, default=False)

SECRET_KEY = config("SECRET_KEY", default="")
if not SECRET_KEY:
    if DEBUG:
        # Local development only. Never used when DEBUG=False.
        SECRET_KEY = "django-insecure-local-dev-only-change-me"
    else:
        raise ImproperlyConfigured(
            "SECRET_KEY is not set. Add it to your environment variables / .env file."
        )

ALLOWED_HOSTS = config("ALLOWED_HOSTS", cast=Csv(), default="127.0.0.1,localhost")

# Full origins with scheme, e.g. "https://coursehub.onrender.com"
CSRF_TRUSTED_ORIGINS = config("CSRF_TRUSTED_ORIGINS", cast=Csv(), default="")

BASE_URL = config("BASE_URL", default="http://127.0.0.1:8000")


# ---------------------------------------------------------------------------
# Applications
# ---------------------------------------------------------------------------

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # third party
    "django_htmx",
    "tailwind",
    "theme",
    # internal
    "courses.apps.CoursesConfig",
    "emails.apps.EmailsConfig",
]

TAILWIND_APP_NAME = "theme"
INTERNAL_IPS = ["127.0.0.1"]
# Path to npm on YOUR machine (only needed for `manage.py tailwind ...`).
# Set it in .env, e.g. NPM_BIN_PATH=C:\Program Files\nodejs\npm.cmd
NPM_BIN_PATH = config("NPM_BIN_PATH", default="npm")

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    # Serves collected static files in production (must be right after SecurityMiddleware)
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "django_htmx.middleware.HtmxMiddleware",
]

if DEBUG:
    INSTALLED_APPS.append("django_browser_reload")
    MIDDLEWARE.append("django_browser_reload.middleware.BrowserReloadMiddleware")

ROOT_URLCONF = "coursehub.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [TEMPLATE_DIR, TEMPLATE_DIR / "videos" / "snippets"],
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

WSGI_APPLICATION = "coursehub.wsgi.application"


# ---------------------------------------------------------------------------
# Database (SQLite for now; production database is configured in the deployment step)
# ---------------------------------------------------------------------------

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
        "OPTIONS": {
            "timeout": 60,
            "transaction_mode": "IMMEDIATE",
        },
    }
}


# ---------------------------------------------------------------------------
# Passwords (used by the Django admin)
# ---------------------------------------------------------------------------

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]


# ---------------------------------------------------------------------------
# Internationalization
# ---------------------------------------------------------------------------

LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True


# ---------------------------------------------------------------------------
# Static & media files
# ---------------------------------------------------------------------------

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"  # filled by `collectstatic`

STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {
        # Compressed (gzip/brotli) files served by WhiteNoise. The non-manifest
        # version is used so a missing `collectstatic` never crashes a page.
        "BACKEND": "whitenoise.storage.CompressedStaticFilesStorage",
    },
}

# Course images and lesson videos are stored on Cloudinary, not here.
MEDIA_URL = "/media/"
MEDIA_ROOT = LOCAL_CDN / "media"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"


# ---------------------------------------------------------------------------
# Email
# ---------------------------------------------------------------------------

EMAIL_BACKEND = config(
    "EMAIL_BACKEND", default="django.core.mail.backends.smtp.EmailBackend"
)
EMAIL_HOST = config("EMAIL_HOST", default="smtp.gmail.com")
EMAIL_PORT = config("EMAIL_PORT", cast=int, default=587)
EMAIL_HOST_USER = config("EMAIL_HOST_USER", default="")
EMAIL_HOST_PASSWORD = config("EMAIL_HOST_PASSWORD", default="")
EMAIL_USE_TLS = config("EMAIL_USE_TLS", cast=bool, default=True)  # port 587
EMAIL_USE_SSL = config("EMAIL_USE_SSL", cast=bool, default=False)  # port 465
EMAIL_TIMEOUT = 20
# The address users see in the "From" field and in on-screen messages
DEFAULT_FROM_EMAIL = config("DEFAULT_FROM_EMAIL", default=EMAIL_HOST_USER)
SERVER_EMAIL = DEFAULT_FROM_EMAIL
EMAIL_ADDRESS = config("EMAIL_ADDRESS", default=DEFAULT_FROM_EMAIL)

# Email-login (magic link) rules
EMAIL_TOKEN_EXPIRE_MINUTES = config("EMAIL_TOKEN_EXPIRE_MINUTES", cast=int, default=30)
EMAIL_TOKEN_COOLDOWN_SECONDS = config("EMAIL_TOKEN_COOLDOWN_SECONDS", cast=int, default=60)
EMAIL_TOKEN_MAX_PER_HOUR = config("EMAIL_TOKEN_MAX_PER_HOUR", cast=int, default=5)

ADMIN_USER_NAME = config("ADMIN_USER_NAME", default="Admin user")
ADMIN_USER_EMAIL = config("ADMIN_USER_EMAIL", default="")
ADMINS = []
MANAGERS = []
if ADMIN_USER_NAME and ADMIN_USER_EMAIL:
    ADMINS = [(ADMIN_USER_NAME, ADMIN_USER_EMAIL)]
    MANAGERS = ADMINS


# ---------------------------------------------------------------------------
# Cloudinary
# ---------------------------------------------------------------------------

CLOUDINARY_CLOUD_NAME = config("CLOUDINARY_CLOUD_NAME", default="")
CLOUDINARY_PUBLIC_API_KEY = config("CLOUDINARY_PUBLIC_API_KEY", default="")
CLOUDINARY_SECRET_API_KEY = config("CLOUDINARY_SECRET_API_KEY", default="")
CLOUDINARY_CLOUD_NAME = config("CLOUDINARY_CLOUD_NAME", default="")
CLOUDINARY_PUBLIC_API_KEY = config("CLOUDINARY_PUBLIC_API_KEY", default="")
CLOUDINARY_SECRET_API_KEY = config("CLOUDINARY_SECRET_API_KEY", default="")
# Only on PythonAnywhere free accounts: http://proxy.server:3128
CLOUDINARY_API_PROXY = config("CLOUDINARY_API_PROXY", default="")

# Configure Cloudinary HERE (settings load before any app is imported).
# The Cloudinary SDK creates its upload connection the moment
# `cloudinary.uploader` is imported (by `cloudinary.models`), so the proxy
# must already be set by then; configuring it later has no effect on uploads.
import cloudinary  # noqa: E402

_cloudinary_options = {
    "cloud_name": CLOUDINARY_CLOUD_NAME,
    "api_key": CLOUDINARY_PUBLIC_API_KEY,
    "api_secret": CLOUDINARY_SECRET_API_KEY,
    "secure": True,
}
if CLOUDINARY_API_PROXY:
    _cloudinary_options["api_proxy"] = CLOUDINARY_API_PROXY
cloudinary.config(**_cloudinary_options)


# ---------------------------------------------------------------------------
# Production-only security (active automatically when DEBUG=False)
# ---------------------------------------------------------------------------

if not DEBUG:
    # Most hosts (Render, PythonAnywhere, ...) terminate HTTPS at a proxy
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SECURE_SSL_REDIRECT = config("SECURE_SSL_REDIRECT", cast=bool, default=True)
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    # HSTS tells browsers "HTTPS only". Start at 0, raise it (e.g. 3600, then
    # 31536000) only after the live site works correctly over HTTPS.
    SECURE_HSTS_SECONDS = config("SECURE_HSTS_SECONDS", cast=int, default=0)
    SECURE_HSTS_INCLUDE_SUBDOMAINS = config(
        "SECURE_HSTS_INCLUDE_SUBDOMAINS", cast=bool, default=False
    )
    SECURE_HSTS_PRELOAD = False

SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "same-origin"
X_FRAME_OPTIONS = "DENY"
SESSION_COOKIE_HTTPONLY = True


# ---------------------------------------------------------------------------
# Logging (to the console, which is what hosting dashboards show)
# ---------------------------------------------------------------------------

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "simple": {"format": "{levelname} {asctime} {name}: {message}", "style": "{"},
    },
    "handlers": {
        "console": {"class": "logging.StreamHandler", "formatter": "simple"},
    },
    "root": {"handlers": ["console"], "level": "INFO"},
    "loggers": {
        "django": {"handlers": ["console"], "level": config("DJANGO_LOG_LEVEL", default="INFO"), "propagate": False},
    },
}
