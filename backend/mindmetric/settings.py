"""
Django settings for the MindMetric AI backend.

Serves the API consumed by frontend/ (and, transitionally, by the original
`MindMetric AI.dc.html` mockup if its inline script is pointed at these
endpoints instead of its hardcoded JS constants). This file intentionally
stays close to Django defaults — swap SECRET_KEY / DATABASES / ALLOWED_HOSTS
for real values via environment variables in production.
"""
import os
from pathlib import Path
from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY', 'dev-only-not-for-production')
DEBUG = os.environ.get('DJANGO_DEBUG', '1') == '1'
ALLOWED_HOSTS = os.environ.get('DJANGO_ALLOWED_HOSTS', 'localhost,127.0.0.1').split(',')

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    'rest_framework',
    'rest_framework_simplejwt',
    'corsheaders',

    'apps.accounts',
    'apps.assessments',
    'apps.scoring',
    'apps.reviews',
    'apps.analytics',
    'apps.videocalls',
    'apps.support',
    'apps.development',
    'apps.curriculum',
]

# Pilot access is explicit; content imports remain draft until an admin publishes.
# Preview mode: an empty email+password on the login form signs in as a shared
# demo student/admin. Set PASSWORDLESS_LOGIN=0 to turn it off.
PASSWORDLESS_LOGIN = os.environ.get('PASSWORDLESS_LOGIN', '1') == '1'
# Demo mode for presentations: test accounts get sample results (fill_demo_results)
# and the landing page counts them, under a "demo data" notice. Set
# LANDING_DEMO_DATA=0 to show real numbers only.
LANDING_DEMO_DATA = os.environ.get('LANDING_DEMO_DATA', '1') == '1'
DEVELOPMENT_CLUSTER1_ENABLED =os.environ.get('DEVELOPMENT_CLUSTER1_ENABLED', '0') == '1'

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'corsheaders.middleware.CorsMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'mindmetric.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'mindmetric.wsgi.application'

import dj_database_url  # noqa: E402

# Render's filesystem is ephemeral: never silently deploy against SQLite.
if os.environ.get('RENDER') and not os.environ.get('DATABASE_URL'):
    raise ImproperlyConfigured('DATABASE_URL is required on Render.')
if os.environ.get('DATABASE_URL') and not os.environ['DATABASE_URL'].startswith(
    ('postgres://', 'postgresql://')
):
    raise ImproperlyConfigured('DATABASE_URL must be a PostgreSQL URL.')

# Render (and most PaaS) inject DATABASE_URL for the managed Postgres instance;
# fall back to local SQLite when it's unset so `runserver` keeps working as-is.
if os.environ.get('DATABASE_URL'):
    DATABASES = {
        'default': dj_database_url.config(conn_max_age=600, ssl_require=True),
    }
else:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': BASE_DIR / 'db.sqlite3',
        }
    }

AUTH_USER_MODEL = 'accounts.User'

# Self-registration (apps.accounts.serializers.RegisterSerializer) only accepts
# emails on this domain — there's no SMTP/email-verification infra in this
# project, so the domain check is the only gate against non-student sign-ups.
UNIVERSITY_EMAIL_DOMAIN = 'university.edu'

# Deliberately empty: students kept failing to register because of Django's
# default complexity rules, so self-registration accepts any non-empty
# password (see apps.accounts.serializers.RegisterSerializer).
AUTH_PASSWORD_VALIDATORS = []

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STORAGES = {
    'staticfiles': {
        'BACKEND': 'whitenoise.storage.CompressedManifestStaticFilesStorage',
    },
}
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        # simplejwt's, plus refusing tokens older than User.tokens_valid_after.
        'apps.accounts.authentication.JWTAuthentication',
    ),
    'DEFAULT_PERMISSION_CLASSES': (
        'rest_framework.permissions.IsAuthenticated',
    ),
    # Applied only where a view opts in via `throttle_scope` — apps.support,
    # whose write endpoints are the only student-authored, unbounded-volume
    # writes in the product (see its _StudentThrottle), and the password change,
    # which checks the current password and so must not allow guessing it.
    'DEFAULT_THROTTLE_RATES': {
        'support-thread': '5/day',
        'support-message': '30/hour',
        'password-change': '10/hour',
        'development-session': '30/hour',
        'development-answer': '300/hour',
    },
}

from datetime import timedelta  # noqa: E402

SIMPLE_JWT = {
    # simplejwt's 5-minute default is too short for local dev/demo sessions
    # (an expired-but-still-attached access token 401s even AllowAny views,
    # since authentication is validated before permissions are checked).
    'ACCESS_TOKEN_LIFETIME': timedelta(hours=12),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),
}

CORS_ALLOWED_ORIGINS = os.environ.get(
    'CORS_ALLOWED_ORIGINS', 'http://localhost:5173'
).split(',')

# LiveKit Cloud project backing apps.videocalls — the backend only ever mints
# short-lived join tokens with these; media/signaling never touches our server.
LIVEKIT_URL = os.environ.get('LIVEKIT_URL', '')
LIVEKIT_API_KEY = os.environ.get('LIVEKIT_API_KEY', '')
LIVEKIT_API_SECRET = os.environ.get('LIVEKIT_API_SECRET', '')

from corsheaders.defaults import default_headers  # noqa: E402

# X-Language carries the student/teacher/admin's ru/uz choice (see apps.i18n) —
# not one of corsheaders' default allowed headers, so it must be added explicitly
# or the browser's CORS preflight strips it before it reaches the view.
CORS_ALLOW_HEADERS = list(default_headers) + ['x-language']
