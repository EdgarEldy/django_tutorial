"""Django's user, with a unique email and an administrative lock.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Django's user, with a unique email and an administrative lock.

    `is_active` plays the part of "enabled". Roles and permissions are
    Django's own groups and permissions.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    email = models.EmailField("email address", unique=True)
    account_locked = models.BooleanField(default=False)

    REQUIRED_FIELDS = ["email"]
