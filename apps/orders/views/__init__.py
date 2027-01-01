"""Pages of the orders and the dashboard.

Without `view_order`, a user only reaches the orders they created.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from apps.orders.views.dashboard import DashboardView
from apps.orders.views.order_list import OrderListView
from apps.orders.views.order_detail import OrderDetailView
from apps.orders.views.order_form_mixin import OrderFormMixin
from apps.orders.views.order_create import OrderCreateView
from apps.orders.views.order_update import OrderUpdateView
from apps.orders.views.order_delete import OrderDeleteView
from apps.orders.views.confirm import confirm
from apps.orders.views.cancel import cancel
from apps.orders.views.summary import summary

__all__ = [
    "DashboardView",
    "OrderListView",
    "OrderDetailView",
    "OrderFormMixin",
    "OrderCreateView",
    "OrderUpdateView",
    "OrderDeleteView",
    "confirm",
    "cancel",
    "summary",
]
