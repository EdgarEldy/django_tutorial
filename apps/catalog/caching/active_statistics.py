"""Number and average price of the active products, from the cache.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.core.cache import cache

from apps.catalog.caching.constants import STATISTICS_KEY
from apps.catalog.models import Product


STATISTICS_TIMEOUT = 10 * 60


def active_statistics():
    """Number and average price of the active products, from the cache."""
    return cache.get_or_set(
        STATISTICS_KEY, lambda: Product.objects.filter(active=True).statistics(), STATISTICS_TIMEOUT
    )
