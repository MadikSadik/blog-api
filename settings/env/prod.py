from settings import conf
from settings.base import *

DEBUG = False

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': conf.BLOG_DB_NAME,
        'USER': conf.BLOG_DB_USER,
        'PASSWORD': conf.BLOG_DB_PASSWORD,
        'HOST': conf.BLOG_DB_HOST,
        'PORT': conf.BLOG_DB_PORT
    }
}
