"""Start the history of a new order.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.db.models.signals import post_save
from django.dispatch import receiver

from apps.core.history import record
from apps.core.models import HistoryEntry
from apps.orders.models import Order, PendingOrder


@receiver(post_save, sender=Order)
@receiver(post_save, sender=PendingOrder)
def record_creation(sender, instance, created, raw=False, **kwargs):
    """Start the history of a new order."""
    if created and not raw:
        record(instance, HistoryEntry.Action.CREATED, instance.created_by)
