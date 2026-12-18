from pathlib import Path
import secrets

ROOT = Path(__file__).resolve().parent.parent
SECRET_KEY = secrets.token_hex(40) if not (ROOT/'.key').exists() else (ROOT/'.key').read_text()
DEBUG = True
ALLOWED_HOSTS = ['localhost','127.0.0.1']
ROOT_URLCONF = 'config.urls'
INSTALLED_APPS = ['django.contrib.' + name for name in
                  ('admin','auth','contenttypes','sessions','messages','staticfiles')] + ['ledger']
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]
TEMPLATES = [{
    'BACKEND':'django.template.backends.django.DjangoTemplates',
    'APP_DIRS':True,
    'OPTIONS':{'context_processors':[
        'django.template.context_processors.request',
        'django.contrib.auth.context_processors.auth',
        'django.contrib.messages.context_processors.messages',
    ]},
}]
DATABASES = {'default':{
    'ENGINE':'django.db.backends.postgresql',
    'NAME':'minta', 'HOST':'127.0.0.1', 'PORT':'55439',
    'USER':'minta', 'PASSWORD':SECRET_KEY,
}}
AUTH_PASSWORD_VALIDATORS = [{'NAME':'django.contrib.auth.password_validation.'+v}
                            for v in ('MinimumLengthValidator','NumericPasswordValidator')]
LANGUAGE_CODE = 'ru'
TIME_ZONE = 'Asia/Almaty'
STATIC_URL = '/static/'
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
LOGIN_URL = 'login'
LOGIN_REDIRECT_URL = 'home'
LOGOUT_REDIRECT_URL = 'home'

import os
if os.getenv("MINTA_POSTGRES") != "1":
    DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ROOT / "local.sqlite3"}}

