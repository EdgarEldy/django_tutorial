"""Cancel a pending or confirmed order.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.db import transaction

from apps.core.models import HistoryEntry
from apps.orders.models import Order
from apps.orders.services.transition import _transition


@transaction.atomic
def cancel_order(order_id, author=None):
    """Cancel a pending or confirmed order."""
    return _transition(order_id, Order.Status.CANCELLED, HistoryEntry.Action.CANCELLED, author)
