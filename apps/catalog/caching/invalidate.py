"""Forget the statistics and the cached description of the given products.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.core.cache import cache
from django.core.cache.utils import make_template_fragment_key

from apps.catalog.caching.constants import STATISTICS_KEY


def invalidate(product_ids=()):
    """Forget the statistics and the cached description of the given products."""
    cache.delete_many(
        [STATISTICS_KEY, *(make_template_fragment_key("product_description", [pk]) for pk in product_ids)]
    )
