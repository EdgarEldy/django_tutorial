"""Add the `USER` role to a new account.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.auth.models import Group

from apps.accounts.roles.constants import USER


def give_default_role(user):
    """Add the `USER` role to a new account."""
    group, _created = Group.objects.get_or_create(name=USER)
    user.groups.add(group)
