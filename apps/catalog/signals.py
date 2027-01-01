"""Keep the cache and the uploaded files in step with the products.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from apps.catalog import caching
from apps.catalog.models import Product


@receiver([post_save, post_delete], sender=Product)
def forget_cached_product(sender, instance, **kwargs):
    """A change makes the cached values stale."""
    caching.invalidate([instance.pk])


@receiver(post_delete, sender=Product)
def delete_datasheet(sender, instance, **kwargs):
    """Do not keep the file of a deleted product."""
    if instance.datasheet:
        instance.datasheet.delete(save=False)
