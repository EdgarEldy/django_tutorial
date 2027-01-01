"""A change makes the cached values stale.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.db import transaction
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from apps.catalog import caching
from apps.catalog.models import Product


@receiver([post_save, post_delete], sender=Product)
def forget_cached_product(sender, instance, **kwargs):
    """A change makes the cached values stale."""
    pk = instance.pk
    caching.invalidate([pk])
    # Again after the commit: a concurrent read may have cached the old values.
    transaction.on_commit(lambda: caching.invalidate([pk]))
