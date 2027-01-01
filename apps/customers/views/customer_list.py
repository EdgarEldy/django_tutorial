"""List with search and pagination.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.auth.mixins import PermissionRequiredMixin
from django.views.generic import ListView

from apps.customers.models import Customer


class CustomerListView(PermissionRequiredMixin, ListView):
    """List with search and pagination.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    permission_required = "customers.view_customer"
    model = Customer
    paginate_by = 10
    context_object_name = "customers"

    def get_queryset(self):
        """Apply the search of the query string."""
        return super().get_queryset().search(self.request.GET.get("search", ""))

    def get_context_data(self, **kwargs):
        """Keep the term in the search field."""
        return super().get_context_data(search=self.request.GET.get("search", "").strip(), **kwargs)
