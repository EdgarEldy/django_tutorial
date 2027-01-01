"""A member of the USER role, with extra "app.codename" permissions.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.auth.models import Permission

from apps.accounts import roles
from apps.accounts.models import User


def make_user(username="bob", email="bob@test.local", permissions=()):
    """A member of the USER role, with extra "app.codename" permissions."""
    user = User.objects.create_user(username, email)
    roles.give_default_role(user)
    for name in permissions:
        app_label, codename = name.split(".")
        user.user_permissions.add(Permission.objects.get(content_type__app_label=app_label, codename=codename))
    return user
