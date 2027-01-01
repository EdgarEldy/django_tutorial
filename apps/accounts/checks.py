"""System check: the built-in roles must exist.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.core import checks
from django.db import DatabaseError

from apps.accounts.roles import SYSTEM_ROLES


@checks.register(checks.Tags.database)
def check_system_roles(app_configs=None, databases=None, **kwargs):
    """Warn when a built-in role is missing, with `check --database default`."""
    if not databases:
        return []
    from django.contrib.auth.models import Group

    try:
        found = set(Group.objects.filter(name__in=SYSTEM_ROLES).values_list("name", flat=True))
    except DatabaseError:
        return []
    return [
        checks.Warning(
            f"The {name} role is missing.",
            hint="Create it on /roles/, or replay the accounts.0003_default_roles migration.",
            id="accounts.W001",
        )
        for name in SYSTEM_ROLES
        if name not in found
    ]
