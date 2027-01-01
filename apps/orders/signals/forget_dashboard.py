"""The cached figures are stale, now and again after the commit.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.core.cache import cache
from django.db import transaction
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from apps.catalog.models import Category, Product
from apps.customers.models import Customer
from apps.orders.models import Order, PendingOrder
from apps.orders.selectors import DASHBOARD_KEY


@receiver([post_save, post_delete], sender=Order)
@receiver([post_save, post_delete], sender=PendingOrder)
@receiver([post_save, post_delete], sender=Customer)
@receiver([post_save, post_delete], sender=Product)
@receiver([post_save, post_delete], sender=Category)
def forget_dashboard(sender, **kwargs):
    """The cached figures are stale, now and again after the commit."""
    cache.delete(DASHBOARD_KEY)
    transaction.on_commit(lambda: cache.delete(DASHBOARD_KEY))
