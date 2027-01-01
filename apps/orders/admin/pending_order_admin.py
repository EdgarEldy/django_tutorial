"""The same screen, restricted by the proxy manager.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib import admin

from apps.orders.admin.order_admin import OrderAdmin
from apps.orders.models import PendingOrder


@admin.register(PendingOrder)
class PendingOrderAdmin(OrderAdmin):
    """The same screen, restricted by the proxy manager.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    list_filter = ["created_at"]
