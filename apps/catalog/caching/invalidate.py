"""Forget the statistics and the cached description of the given products.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.conf import settings
from django.core.cache import cache
from django.core.cache.utils import make_template_fragment_key

from apps.catalog.caching.constants import STATISTICS_KEY


def invalidate(product_ids=()):
    """Forget the statistics and the cached description of the given products."""
    fragments = [
        make_template_fragment_key("product_description", [pk, language])
        for pk in product_ids
        for language, _name in settings.LANGUAGES
    ]
    cache.delete_many([STATISTICS_KEY, *fragments])
