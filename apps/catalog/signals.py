"""Keep the cache and the uploaded files in step with the products.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.db import transaction
from django.db.models.signals import post_delete, post_save, pre_save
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


@receiver(pre_save, sender=Product)
def delete_replaced_datasheet(sender, instance, raw=False, **kwargs):
    """Remove the former file once its replacement is committed."""
    if raw or not instance.pk:
        return
    former = sender.objects.filter(pk=instance.pk).only("datasheet").first()
    if former and former.datasheet and former.datasheet.name != instance.datasheet.name:
        _delete_after_commit(former.datasheet)


@receiver(post_delete, sender=Product)
def delete_datasheet(sender, instance, **kwargs):
    """Do not keep the file of a deleted product."""
    if instance.datasheet:
        _delete_after_commit(instance.datasheet)


def _delete_after_commit(file):
    """A rolled back transaction must keep its file."""
    storage, name = file.storage, file.name
    transaction.on_commit(lambda: storage.delete(name))
