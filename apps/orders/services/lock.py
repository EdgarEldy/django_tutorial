"""Read an order again, locked until the end of the transaction.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

from apps.orders.models import Order


def _lock(order_id):
    """Read an order again, locked until the end of the transaction."""
    try:
        return Order.objects.select_for_update().get(pk=order_id)
    except Order.DoesNotExist as error:
        raise ValidationError(_("This order no longer exists."), code="not_found") from error
