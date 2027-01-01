"""Lines, actions and history of one order.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.views.generic import DetailView

from apps.orders import selectors


class OrderDetailView(DetailView):
    """Lines, actions and history of one order.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    context_object_name = "order"

    def get_queryset(self):
        """Load everything the page shows."""
        orders = selectors.visible_orders(self.request.user).select_related("customer", "created_by")
        return orders.prefetch_related("items__product", "history__author")
