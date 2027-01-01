"""Add one to a counter that expires `window` seconds after its creation.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.core.cache import cache


def _increment(key, window):
    """Add one to a counter that expires `window` seconds after its creation."""
    cache.add(key, 0, window)
    try:
        return cache.incr(key)
    except ValueError:
        cache.set(key, 1, window)
        return 1
