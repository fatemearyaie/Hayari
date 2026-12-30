from decouple import config
import os
from .base import *

DEBUG = config("DEBUG", default=True, cast=bool)
SECRET_KEY = config("SECRET_KEY")

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': config("POSTGRES_DB"),
        "USER":config("POSTGRES_USER"),
        "PASSWORD":config("POSTGRES_PASSWORD"),
        "HOST":config("POSTGRES_HOST"),
        "PORT":config("POSTGRES_PORT","5432"),
    }
}
