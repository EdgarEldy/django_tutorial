"""Test run: same PostgreSQL engine as production, fast and silent otherwise.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from .local import *  # noqa: F403

DEBUG = False
PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
LOGGING["root"]["level"] = "CRITICAL"  # noqa: F405
LOGGING["loggers"] = {"django.request": {"level": "CRITICAL"}}  # noqa: F405
