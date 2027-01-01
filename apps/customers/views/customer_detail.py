"""Everything known about one customer.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.auth.mixins import PermissionRequiredMixin
from django.views.generic import DetailView

from apps.customers.models import Customer


class CustomerDetailView(PermissionRequiredMixin, DetailView):
    """Everything known about one customer.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    permission_required = "customers.view_customer"
    queryset = Customer.objects.prefetch_related("orders")
    context_object_name = "customer"
