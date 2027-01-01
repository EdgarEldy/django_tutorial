"""Everything known about one customer.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.auth.mixins import PermissionRequiredMixin
from django.db.models import Sum
from django.views.generic import DetailView

from apps.customers.models import Customer
from apps.orders.models import Order, OrderItem


class CustomerDetailView(PermissionRequiredMixin, DetailView):
    """Everything known about one customer.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    permission_required = "customers.view_customer"
    queryset = Customer.objects.prefetch_related("orders")
    context_object_name = "customer"

    def get_context_data(self, **kwargs):
        """Add what the confirmed orders amount to and the products they hold."""
        context = super().get_context_data(**kwargs)
        confirmed = self.object.orders.filter(status=Order.Status.CONFIRMED)
        context["confirmed_total"] = confirmed.aggregate(total=Sum("total_amount"))["total"] or 0
        context["ordered_items"] = (
            OrderItem.objects.filter(order__in=confirmed)
            .select_related("product", "order")
            .order_by("-order__created_at", "-order_id", "pk")
        )
        return context
