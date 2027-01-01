"""Only the orders still open.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.db import models

from apps.orders.models.order import Order


class PendingOrderManager(models.Manager):
    """Only the orders still open.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def get_queryset(self):
        """Filter on the status."""
        return super().get_queryset().filter(status=Order.Status.PENDING)
