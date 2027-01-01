"""Permissions offered on the role form and the permission list.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.auth.models import Permission
from django.db.models import Q


# (application, model) pairs whose permissions make up a role.
MANAGED_MODELS = [
    ("catalog", "category"),
    ("catalog", "product"),
    ("customers", "customer"),
    ("orders", "order"),
    ("auth", "group"),
    ("accounts", "user"),
]


def managed_permissions():
    """Permissions offered on the role form and the permission list."""
    wanted = Q()
    for app_label, model in MANAGED_MODELS:
        wanted |= Q(content_type__app_label=app_label, content_type__model=model)
    return (
        Permission.objects.filter(wanted)
        .select_related("content_type")
        .order_by("content_type__app_label", "content_type__model", "codename")
    )
