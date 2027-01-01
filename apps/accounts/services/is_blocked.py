"""Tell whether this address has failed too often on this account.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.core.cache import cache

from apps.accounts.services.source_key import _source_key


MAX_ATTEMPTS_PER_SOURCE = 5


def is_blocked(request, identifier):
    """Tell whether this address has failed too often on this account."""
    return cache.get(_source_key(request, identifier), 0) >= MAX_ATTEMPTS_PER_SOURCE
