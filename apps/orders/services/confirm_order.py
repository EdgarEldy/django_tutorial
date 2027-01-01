"""Confirm a pending order; receivers of `order_confirmed` are told.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.db import transaction

from apps.catalog.models import Product
from apps.core.models import HistoryEntry
from apps.orders.models import Order, OrderItem
from apps.orders.services.lock import _lock
from apps.orders.services.refuse_inactive import _refuse_inactive
from apps.orders.services.transition import _transition
from apps.orders.signals_definitions import order_confirmed


@transaction.atomic
def confirm_order(order_id, author=None):
    """Confirm a pending order; receivers of `order_confirmed` are told."""
    # Lock the order, then its products, before checking: neither can change meanwhile.
    _lock(order_id)
    ids = OrderItem.objects.filter(order_id=order_id).values("product_id")
    _refuse_inactive(Product.objects.select_for_update().filter(pk__in=ids).order_by("pk"))
    order = _transition(order_id, Order.Status.CONFIRMED, HistoryEntry.Action.CONFIRMED, author)
    order_confirmed.send(sender=Order, order=order)
    return order
