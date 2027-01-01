"""Pages of the orders, reserved to administrators, and the dashboard.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from asgiref.sync import sync_to_async
from django.contrib import messages
from django.core.exceptions import PermissionDenied, ValidationError
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _
from django.views.decorators.http import require_GET, require_POST
from django.views.generic import CreateView, DeleteView, DetailView, ListView, TemplateView, UpdateView

from apps.core.mixins import ModalDeleteMixin, ModalFormMixin, StaffRequiredMixin
from apps.orders import selectors, services
from apps.orders.forms import OrderFilterForm, OrderForm, OrderItemFormSet
from apps.orders.models import Order


class DashboardView(TemplateView):
    """Home page: store figures for administrators, a welcome for the others.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    template_name = "core/dashboard.html"

    def get_context_data(self, **kwargs):
        """Figures are only computed for administrators."""
        context = super().get_context_data(**kwargs)
        if self.request.user.is_staff:
            context["figures"] = selectors.dashboard_figures()
        return context


class OrderListView(StaffRequiredMixin, ListView):
    """List with customer and status filters.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    paginate_by = 10
    context_object_name = "orders"

    def get_queryset(self):
        """Apply the valid filters."""
        self.filter_form = OrderFilterForm(self.request.GET)
        self.filter_form.is_valid()
        criteria = {k: v for k, v in getattr(self.filter_form, "cleaned_data", {}).items() if v}
        return Order.objects.select_related("customer").filter(**criteria)

    def get_context_data(self, **kwargs):
        """Give the filter form to the template."""
        return super().get_context_data(filter_form=self.filter_form, **kwargs)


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


class OrderFormMixin(StaffRequiredMixin, ModalFormMixin):
    """The order and its lines, saved together by the service.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    model = Order
    form_class = OrderForm
    success_url = reverse_lazy("orders_index")
    fragment_template_name = "orders/order_form_fragment.html"
    page_template_name = "orders/order_form_page.html"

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


class OrderCreateView(OrderFormMixin, CreateView):
    """New order.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    modal_title = _("Create order")
    submit_label = _("Create")
    success_message = _("The order has been created.")


class OrderUpdateView(OrderFormMixin, UpdateView):
    """Change of a pending order.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    modal_title = _("Edit order")
    submit_label = _("Save changes")
    success_message = _("The order has been updated.")

    def get_object(self, queryset=None):
        """Refuse an order that is no longer pending."""
        order = super().get_object(queryset)
        if not order.is_pending:
            raise PermissionDenied
        return order


class OrderDeleteView(StaffRequiredMixin, ModalDeleteMixin, DeleteView):
    """Confirmation, then deletion of a pending order.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    model = Order
    success_url = reverse_lazy("orders_index")
    modal_title = _("Delete order")
    success_message = _("The order has been deleted.")

    def form_valid(self, form):
        """The service enforces the pending rule."""
        try:
            services.delete_order(self.object.pk)
        except ValidationError as error:
            messages.error(self.request, " ".join(error.messages))
        else:
            messages.success(self.request, self.success_message)
        return self.done(self.get_success_url())


def _change_status(request, pk, service, success):
    """Common part of the confirm and cancel actions."""
    if not request.user.is_staff:
        raise PermissionDenied
    order = get_object_or_404(Order, pk=pk)
    try:
        service(order.pk, request.user)
    except ValidationError as error:
        messages.error(request, " ".join(error.messages))
    else:
        messages.success(request, success)
    return redirect(order)


@require_POST
def confirm(request, pk):
    """Confirm an order."""
    return _change_status(request, pk, services.confirm_order, _("The order has been confirmed."))


@require_POST
def cancel(request, pk):
    """Cancel an order."""
    return _change_status(request, pk, services.cancel_order, _("The order has been cancelled."))


@require_GET
async def summary(request):
    """Sales per status, in an asynchronous view."""
    user = await request.auser()
    if not user.is_staff:
        raise PermissionDenied
    context = await selectors.sales_summary()
    # Template context processors are synchronous.
    return await sync_to_async(render)(request, "orders/summary.html", context)
