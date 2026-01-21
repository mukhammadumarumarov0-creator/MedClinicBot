from pathlib import Path
from decouple import config
from django.templatetags.static import static
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _


SECRET_KEY = config("SECRET_KEY")
BASE_DIR = Path(__file__).resolve().parent.parent
DEBUG = config('DEBUG', cast=bool)


#ALLOWED_HOSTS = config("ALLOWED_HOSTS").split(',')
#CSRF_TRUSTED_ORIGINS = ["https://student-office.uz"]

ALLOWED_HOSTS=['*']

# Application definition

INSTALLED_APPS = [
    "unfold",  # before django.contrib.admin
    "unfold.contrib.filters",  # optional, if special filters are needed
    "unfold.contrib.forms",  # optional, if special form elements are needed
    "unfold.contrib.inlines",  # optional, if special inlines are needed
    "unfold.contrib.import_export",  # optional, if django-import-export package is used
    "unfold.contrib.guardian",  # optional, if django-guardian package is used
    "unfold.contrib.simple_history", 
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    "whitenoise.runserver_nostatic",
    'django.contrib.staticfiles',

    'bot',
]

BOT_HOST = config("BOT_HOST")
BOT_TOKEN= config("BOT_TOKEN")
BOT_WEBHOOK_URL = f"{BOT_HOST}/bot-webhook/webhook/{BOT_TOKEN.split(':')[0]}/updates"


SITE_ID = 1

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    "whitenoise.middleware.WhiteNoiseMiddleware",
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': ['templates'],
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

WSGI_APPLICATION = 'config.wsgi.application'


# Database
# https://docs.djangoproject.com/en/5.1/ref/settings/#databases

# DATABASES = {
#     'default': {
#         'ENGINE': 'django.db.backends.sqlite3',
#         'NAME': BASE_DIR / 'db.db',
#     }
# }

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': 'bot.db'
    }
}


# Password validation
# https://docs.djangoproject.com/en/5.1/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]




UNFOLD = {
    "SITE_TITLE": "KonkursBot | Administration",  # Brauzer title
    "SITE_HEADER": "KonkursBot",                  # Admin panel sarlavhasi
    "SITE_SUBHEADER": "Telegram Bot",             # Qo‘shimcha kichik sarlavha
    "SITE_URL": "/",                               # Panelning asosiy URL

    "SHOW_HISTORY": False,         # Object history ko‘rsatiladi
    "SHOW_VIEW_ON_SITE": True,     # "View on site" tugmasi ko‘rsatiladi
    "SHOW_BACK_BUTTON": True,      # "Back" tugmasi ko‘rsatiladi

    "BORDER_RADIUS": "10px",       # Kartalar va oynalar radiusi

    # Custom CSS va JS
    "STYLES": [
        lambda request: static("css/styles.css"),  # O‘z CSS faylingiz
    ],
    "SCRIPTS": [
        lambda request: static("js/scripts.js"),   # O‘z JS faylingiz
    ],

    "SIDEBAR": {
        "show_search": True,             # Sidebar qidiruv maydoni
        "show_all_applications": True,   # "All Applications" bo‘limi
        "navigation": [
            # Foydalanuvchilar bo‘limi
            {
                "title": _("Foydalanuvchilar"),
                "separator": False,
                "collapsible": False,
                "items": [
                    {
                        "title": _("Foydalanuvchilar"),
                        "icon": "person",
                        "link": reverse_lazy("admin:bot_user_changelist"),
                        "permission": lambda request: request.user.has_perm("bot.view_user"),
                    },
                    {
                        "title": _("Arizalar"),
                        "icon": "assignment",
                        "link": reverse_lazy("admin:bot_userapplication_changelist"),
                        "permission": lambda request: request.user.has_perm("bot.view_userapplication"),
                    },
                ]
            },

            # Yo‘nalishlar / MedDirections bo‘limi
            {
                "title": _("Yo‘nalishlar"),
                "separator": False,
                "collapsible": True,
                "items": [
                    {
                        "title": _("Yo‘nalishlar"),
                        "icon": "medical_services",
                        "link": reverse_lazy("admin:bot_meddirection_changelist"),
                        "permission": lambda request: request.user.has_perm("bot.view_meddirection"),
                    },
                    {
                        "title": _("Shifokorlar"),
                        "icon": "local_hospital",
                        "link": reverse_lazy("admin:bot_doctor_changelist"),
                        "permission": lambda request: request.user.has_perm("bot.view_doctor"),
                    },
                ]
            },

            # Savollar bo‘limi
            {
                "title": _("Savollar"),
                "separator": False,
                "collapsible": True,
                "items": [
                    {
                        "title": _("Savollar"),
                        "icon": "question_answer",
                        "link": reverse_lazy("admin:bot_question_changelist"),
                        "permission": lambda request: request.user.has_perm("bot.view_question"),
                    },
                    {
                        "title": _("Variantlar"),
                        "icon": "check_box",
                        "link": reverse_lazy("admin:bot_questionoption_changelist"),
                        "permission": lambda request: request.user.has_perm("bot.view_questionoption"),
                    },
                ]
            },

            # Postlar bo‘limi
            {
                "title": _("Postlar"),
                "separator": False,
                "collapsible": True,
                "items": [
                    {
                        "title": _("Yo‘nalish postlari"),
                        "icon": "post_add",
                        "link": reverse_lazy("admin:bot_directionpost_changelist"),
                        "permission": lambda request: request.user.has_perm("bot.view_directionpost"),
                    },
                ]
            },
        ],
    },
}


  



# Internationalization
# https://docs.djangoproject.com/en/5.1/topics/i18n/

LANGUAGE_CODE = 'uz'

TIME_ZONE = 'Asia/Tashkent'

USE_I18N = True
USE_TZ = True


# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/5.1/howto/static-files/

STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATICFILES_DIRS = [
    # BASE_DIR / 'static',
]

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'


AUTH_USER_MODEL = 'bot.User'

# Default primary key field type
# https://docs.djangoproject.com/en/5.1/ref/settings/#default-auto-field

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
