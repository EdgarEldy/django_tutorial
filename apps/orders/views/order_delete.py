"""Confirmation, then deletion of a pending order.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib import messages
from django.contrib.auth.mixins import PermissionRequiredMixin
from django.core.exceptions import ValidationError
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _
from django.views.generic import DeleteView

from apps.core.mixins import ModalDeleteMixin
from apps.orders import selectors, services
from apps.orders.models import Order


class OrderDeleteView(PermissionRequiredMixin, ModalDeleteMixin, DeleteView):
    """Confirmation, then deletion of a pending order.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    permission_required = "orders.delete_order"
    model = Order
    success_url = reverse_lazy("orders_index")
    modal_title = _("Delete order")
    success_message = _("The order has been deleted.")

    def get_queryset(self):
        """Limited to the orders the user can see."""
        return selectors.visible_orders(self.request.user)

    def form_valid(self, form):
        """The service enforces the pending rule."""
        try:
            services.delete_order(self.object.pk)
        except ValidationError as error:
            messages.error(self.request, " ".join(error.messages))
        else:
            messages.success(self.request, self.success_message)
        return self.done(self.get_success_url())
