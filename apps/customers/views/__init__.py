"""Pages of the customers, each protected by a permission on `Customer`.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from apps.customers.views.customer_list import CustomerListView
from apps.customers.views.customer_detail import CustomerDetailView
from apps.customers.views.customer_create import CustomerCreateView
from apps.customers.views.customer_update import CustomerUpdateView
from apps.customers.views.customer_delete import CustomerDeleteView

__all__ = [
    "CustomerListView",
    "CustomerDetailView",
    "CustomerCreateView",
    "CustomerUpdateView",
    "CustomerDeleteView",
]
