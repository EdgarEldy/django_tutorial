"""The figures of the dashboard, from the cache when possible.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.core.cache import cache

from apps.orders.selectors.compute_dashboard import _compute_dashboard


DASHBOARD_KEY = "orders:dashboard"
DASHBOARD_TIMEOUT = 5 * 60


def dashboard_figures():
    """The figures of the dashboard, from the cache when possible."""
    return cache.get_or_set(DASHBOARD_KEY, _compute_dashboard, DASHBOARD_TIMEOUT)
