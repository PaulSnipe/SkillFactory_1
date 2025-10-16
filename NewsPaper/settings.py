import os
from pathlib import Path
from celery.schedules import crontab

# ====== Базовые пути ======
BASE_DIR = Path(__file__).resolve().parent.parent

# ====== Секретный ключ и дебаг ======
SECRET_KEY = '91ywiz5u+vyul^4y39t(%g!oen92lml2qx=h3#-bd%y=h2dx2u'  # для локальной разработки
DEBUG = True
ALLOWED_HOSTS = []

# ====== Приложения ======
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.sites',

    'allauth',
    'allauth.account',
    'allauth.socialaccount',
    'allauth.socialaccount.providers.yandex',

    'news',       # твое приложение новостей
    'NewsPaper',  # если есть свои шаблоны и модели
]

SITE_ID = 1

# ====== Мидлвары ======
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'allauth.account.middleware.AccountMiddleware',
]

ROOT_URLCONF = 'NewsPaper.urls'

# ====== Шаблоны ======
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],  # default.html сюда
        'APP_DIRS': True,  # ищет templates в приложениях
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

WSGI_APPLICATION = 'NewsPaper.wsgi.application'

# ====== База данных ======
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',  # файл базы должен быть здесь
    }
}

# ====== Пароли ======
AUTH_PASSWORD_VALIDATORS = []

# ====== Локаль и время ======
LANGUAGE_CODE = 'ru-ru'
TIME_ZONE = 'Europe/Moscow'
USE_I18N = True
USE_TZ = True

# ====== Статика ======
STATIC_URL = '/static/'
STATICFILES_DIRS = [BASE_DIR / 'static']  # если есть папка static

# ====== Allauth ======
LOGIN_URL = '/accounts/login/'
LOGIN_REDIRECT_URL = '/'
LOGOUT_REDIRECT_URL = '/'

ACCOUNT_AUTHENTICATION_METHOD = 'username'
ACCOUNT_EMAIL_REQUIRED = True
ACCOUNT_EMAIL_VERIFICATION = 'none'
ACCOUNT_USERNAME_REQUIRED = True
ACCOUNT_SIGNUP_PASSWORD_ENTER_TWICE = True

SOCIALACCOUNT_PROVIDERS = {
    'yandex': {
        'SCOPE': ['login:email', 'login:info'],
        'AUTH_PARAMS': {'access_type': 'online'},
    }
}

# ====== Email для локальной разработки ======
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'

# ====== Celery ======
REDIS_HOST = 'redis-14812.c274.us-east-1-3.ec2.redns.redis-cloud.com'
REDIS_PORT = 14812
REDIS_PASSWORD = '25W5mJwREP19INmHPWEPCXmEfAtq2F5K'  # твой реальный пароль

CELERY_BROKER_URL = f'redis://:{REDIS_PASSWORD}@{REDIS_HOST}:{REDIS_PORT}/0'
CELERY_RESULT_BACKEND = f'redis://:{REDIS_PASSWORD}@{REDIS_HOST}:{REDIS_PORT}/0'
CELERY_ACCEPT_CONTENT = ['json']
CELERY_TASK_SERIALIZER = 'json'
CELERY_RESULT_SERIALIZER = 'json'
CELERY_TIMEZONE = 'Europe/Moscow'

CELERY_BEAT_SCHEDULE = {
    'weekly_news': {
        'task': 'news.tasks.send_weekly_news',
        'schedule': crontab(hour=8, minute=0, day_of_week=1),  # каждый понедельник в 8:00
    },
}
