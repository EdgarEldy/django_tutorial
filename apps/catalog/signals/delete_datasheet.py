"""Do not keep the file of a deleted product.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.db.models.signals import post_delete
from django.dispatch import receiver

from apps.catalog.models import Product
from apps.catalog.signals.delete_after_commit import _delete_after_commit


@receiver(post_delete, sender=Product)
def delete_datasheet(sender, instance, **kwargs):
    """Do not keep the file of a deleted product."""
    if instance.datasheet:
        _delete_after_commit(instance.datasheet)
