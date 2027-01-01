"""A member of the ADMIN role.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.auth.models import Group

from apps.accounts import roles
from apps.accounts.models import User


def make_admin(username="admin", email="admin@test.local"):
    """A member of the ADMIN role."""
    user = User.objects.create_user(username, email, is_staff=True)
    user.groups.add(Group.objects.get(name=roles.ADMIN))
    return user
