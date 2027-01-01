"""Accounts an editor may manage.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.auth import get_user_model


def manageable_accounts(editor):
    """Superuser accounts are left to superusers."""
    accounts = get_user_model()._default_manager.order_by("username")
    return accounts if editor.is_superuser else accounts.filter(is_superuser=False)
