"""Erase a pending order with its lines.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.db import transaction

from apps.orders.services.lock import _lock
from apps.orders.services.require_pending import _require_pending


@transaction.atomic
def delete_order(order_id):
    """Erase a pending order with its lines."""
    order = _lock(order_id)
    _require_pending(order)
    order.delete()
