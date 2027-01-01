"""The order and its lines, saved together by the service.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib import messages
from django.contrib.auth.mixins import PermissionRequiredMixin
from django.core.exceptions import ValidationError
from django.urls import reverse_lazy

from apps.core.mixins import ModalFormMixin
from apps.orders import selectors, services
from apps.orders.forms import OrderForm, OrderItemFormSet
from apps.orders.models import Order


class OrderFormMixin(PermissionRequiredMixin, ModalFormMixin):
    """The order and its lines, saved together by the service.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    model = Order
    form_class = OrderForm
    success_url = reverse_lazy("orders_index")
    fragment_template_name = "orders/order_form_fragment.html"
    page_template_name = "orders/order_form_page.html"

    def get_queryset(self):
        """Someone else's order does not exist for this user."""
        return selectors.visible_orders(self.request.user)

    def get_formset(self):
        """The lines, bound on POST."""
        if not hasattr(self, "_formset"):
            data = self.request.POST if self.request.method == "POST" else None
            self._formset = OrderItemFormSet(data, instance=self.object or Order(), form_kwargs={"order": self.object})
        return self._formset

    def get_context_data(self, **kwargs):
        """Add the lines to the form."""
        return super().get_context_data(formset=self.get_formset(), **kwargs)

    def form_valid(self, form):
        """Validate the lines, then let the service write everything."""
        formset = self.get_formset()
        if not formset.is_valid():
            return self.form_invalid(form)
        lines = [
            (data["product"], data["quantity"])
            for data in formset.cleaned_data
            if data and not data.get("DELETE")
        ]
        # The model form has already copied the customer on `self.object`.
        former = self.object if self.object and self.object.pk else None
        try:
            order = services.save_order(
                customer=form.cleaned_data["customer"], lines=lines, author=self.request.user, order=former
            )
        except ValidationError as error:
            form.add_error(None, error)
            return self.form_invalid(form)
        messages.success(self.request, self.success_message)
        return self.done(order.get_absolute_url())
