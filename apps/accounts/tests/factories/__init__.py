"""Accounts used by the tests.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from apps.accounts.tests.factories.make_admin import make_admin
from apps.accounts.tests.factories.make_user import make_user

__all__ = [
    "make_admin",
    "make_user",
]
