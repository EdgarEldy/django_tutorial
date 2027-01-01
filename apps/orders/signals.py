"""Reactions to changes of the orders.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.core.cache import cache
from django.db import transaction
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from apps.catalog.models import Product
from apps.core.history import record
from apps.core.models import HistoryEntry
from apps.customers.models import Customer
from apps.orders.emails import send_confirmation
from apps.orders.models import Order, PendingOrder
from apps.orders.selectors import DASHBOARD_KEY
from apps.orders.signals_definitions import order_confirmed


@receiver(post_save, sender=Order)
@receiver(post_save, sender=PendingOrder)
def record_creation(sender, instance, created, raw=False, **kwargs):
    """Start the history of a new order."""
    if created and not raw:
        record(instance, HistoryEntry.Action.CREATED, instance.created_by)


@receiver(order_confirmed)
def email_confirmation(sender, order, **kwargs):
    """Send the message only once the confirmation is committed.

    `robust` keeps a mail failure from turning a saved confirmation into an error.
    """
    pk = order.pk
    transaction.on_commit(lambda: send_confirmation(pk), robust=True)


@receiver([post_save, post_delete], sender=Order)
@receiver([post_save, post_delete], sender=PendingOrder)
@receiver([post_save, post_delete], sender=Customer)
@receiver([post_save, post_delete], sender=Product)
def forget_dashboard(sender, **kwargs):
    """The cached figures are stale, now and again after the commit."""
    cache.delete(DASHBOARD_KEY)
    transaction.on_commit(lambda: cache.delete(DASHBOARD_KEY))
