"""Pages of the customers, all reserved to administrators.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from apps.core.mixins import ModalDeleteMixin, ModalFormMixin, StaffRequiredMixin
from apps.customers.forms import CustomerForm
from apps.customers.models import Customer


class CustomerListView(StaffRequiredMixin, ListView):
    """List with search and pagination.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    model = Customer
    paginate_by = 10
    context_object_name = "customers"

    def get_queryset(self):
        """Apply the search of the query string."""
        return super().get_queryset().search(self.request.GET.get("search", ""))

    def get_context_data(self, **kwargs):
        """Keep the term in the search field."""
        return super().get_context_data(search=self.request.GET.get("search", "").strip(), **kwargs)


class CustomerDetailView(StaffRequiredMixin, DetailView):
    """Everything known about one customer.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    queryset = Customer.objects.prefetch_related("orders")
    context_object_name = "customer"


class CustomerCreateView(StaffRequiredMixin, ModalFormMixin, CreateView):
    """Creation form.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    model = Customer
    form_class = CustomerForm
    success_url = reverse_lazy("customers_index")
    modal_title = _("Create customer")
    submit_label = _("Create")
    success_message = _("The customer has been created.")


class CustomerUpdateView(StaffRequiredMixin, ModalFormMixin, UpdateView):
    """Edit form.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    model = Customer
    form_class = CustomerForm
    success_url = reverse_lazy("customers_index")
    modal_title = _("Edit customer")
    submit_label = _("Save changes")
    success_message = _("The customer has been updated.")


class CustomerDeleteView(StaffRequiredMixin, ModalDeleteMixin, DeleteView):
    """Confirmation, then deletion by POST.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    model = Customer
    success_url = reverse_lazy("customers_index")
    modal_title = _("Delete customer")
    success_message = _("The customer has been deleted.")
    protected_message = _("This customer has orders and cannot be deleted.")
