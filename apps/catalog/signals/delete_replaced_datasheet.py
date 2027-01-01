"""Remove the former file once its replacement is committed.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.db.models.signals import pre_save
from django.dispatch import receiver

from apps.catalog.models import Product
from apps.catalog.signals.delete_after_commit import _delete_after_commit


@receiver(pre_save, sender=Product)
def delete_replaced_datasheet(sender, instance, raw=False, **kwargs):
    """Remove the former file once its replacement is committed."""
    if raw or not instance.pk:
        return
    former = sender.objects.filter(pk=instance.pk).only("datasheet").first()
    if former and former.datasheet and former.datasheet.name != instance.datasheet.name:
        _delete_after_commit(former.datasheet)
