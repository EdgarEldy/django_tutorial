"""Cached values of the catalogue and their invalidation.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.conf import settings
from django.core.cache import cache
from django.core.cache.utils import make_template_fragment_key

from apps.catalog.models import Product

STATISTICS_KEY = "catalog:statistics"
STATISTICS_TIMEOUT = 10 * 60


def active_statistics():
    """Number and average price of the active products, from the cache."""
    return cache.get_or_set(
        STATISTICS_KEY, lambda: Product.objects.filter(active=True).statistics(), STATISTICS_TIMEOUT
    )


def invalidate(product_ids=()):
    """Forget the statistics and the cached description of the given products."""
    fragments = [
        make_template_fragment_key("product_description", [pk, language])
        for pk in product_ids
        for language, _name in settings.LANGUAGES
    ]
    cache.delete_many([STATISTICS_KEY, *fragments])
