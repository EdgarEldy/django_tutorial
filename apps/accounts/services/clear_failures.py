"""Forget the failures of an account that has just signed in.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.core.cache import cache

from apps.accounts.services.key import _key
from apps.accounts.services.source_key import _source_key


def clear_failures(request, user):
    """Forget the failures of an account that has just signed in."""
    cache.delete_many(
        [
            _key("account", str(user.pk)),
            _key("sources", str(user.pk)),
            _source_key(request, user.get_username()),
        ]
    )
