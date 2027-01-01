"""Everything known about one customer.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.views.generic import DetailView

from apps.core.mixins import StaffRequiredMixin
from apps.customers.models import Customer


class CustomerDetailView(StaffRequiredMixin, DetailView):
    """Everything known about one customer.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    queryset = Customer.objects.prefetch_related("orders")
    context_object_name = "customer"
