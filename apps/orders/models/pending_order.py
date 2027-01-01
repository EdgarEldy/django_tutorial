"""Proxy of `Order`: same table, its own list in the admin.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.utils.translation import gettext_lazy as _

from apps.orders.models.order import Order
from apps.orders.models.pending_order_manager import PendingOrderManager


class PendingOrder(Order):
    """Proxy of `Order`: same table, its own list in the admin.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    objects = PendingOrderManager()

    class Meta:
        proxy = True
        verbose_name = _("pending order")
        verbose_name_plural = _("pending orders")
