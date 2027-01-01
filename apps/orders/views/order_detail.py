"""Lines, actions and history of one order.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.views.generic import DetailView

from apps.core.mixins import StaffRequiredMixin
from apps.orders.models import Order


class OrderDetailView(StaffRequiredMixin, DetailView):
    """Lines, actions and history of one order.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    context_object_name = "order"

    def get_queryset(self):
        """Load everything the page shows."""
        return Order.objects.select_related("customer", "created_by").prefetch_related(
            "items__product", "history__author"
        )
