"""List with customer, product and status filters.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.views.generic import ListView

from apps.orders import selectors
from apps.orders.forms import OrderFilterForm
from apps.orders.models import OrderItem


class OrderListView(ListView):
    """List with customer, product and status filters.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    paginate_by = 10
    context_object_name = "orders"

    def get_queryset(self):
        """Apply the valid filters."""
        self.filter_form = OrderFilterForm(self.request.GET, user=self.request.user)
        self.filter_form.is_valid()
        criteria = {k: v for k, v in getattr(self.filter_form, "cleaned_data", {}).items() if v}
        product = criteria.pop("product", None)
        if product:
            # A subquery keeps one row per order, whatever the number of its lines.
            criteria["pk__in"] = OrderItem.objects.filter(product=product).values("order_id")
        orders = selectors.visible_orders(self.request.user).select_related("customer").prefetch_related("items__product")
        return orders.filter(**criteria)

    def get_context_data(self, **kwargs):
        """Give the filter form to the template."""
        return super().get_context_data(filter_form=self.filter_form, **kwargs)
