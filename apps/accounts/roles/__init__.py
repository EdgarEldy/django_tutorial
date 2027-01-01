"""The two built-in roles and the permissions that can be given to a role.

A role is a Django group. Registration is public, so `USER` only reads the
catalogue: customer data needs a permission an administrator grants.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from apps.accounts.roles.constants import ADMIN, USER, SYSTEM_ROLES
from apps.accounts.roles.managed_permissions import MANAGED_MODELS, managed_permissions
from apps.accounts.roles.give_default_role import give_default_role

__all__ = [
    "ADMIN",
    "USER",
    "SYSTEM_ROLES",
    "MANAGED_MODELS",
    "managed_permissions",
    "give_default_role",
]
