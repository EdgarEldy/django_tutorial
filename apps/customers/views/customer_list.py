"""List with search and pagination.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.views.generic import ListView

from apps.core.mixins import StaffRequiredMixin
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
