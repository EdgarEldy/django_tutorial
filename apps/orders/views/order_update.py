"""Change of a pending order.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.core.exceptions import PermissionDenied
from django.utils.translation import gettext_lazy as _
from django.views.generic import UpdateView

from apps.orders.views.order_form_mixin import OrderFormMixin


class OrderUpdateView(OrderFormMixin, UpdateView):
    """Change of a pending order.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    permission_required = ["orders.change_order", "customers.view_customer"]
    modal_title = _("Edit order")
    submit_label = _("Save changes")
    success_message = _("The order has been updated.")

    def get_object(self, queryset=None):
        """Refuse an order that is no longer pending."""
        order = super().get_object(queryset)
        if not order.is_pending:
            raise PermissionDenied
        return order
