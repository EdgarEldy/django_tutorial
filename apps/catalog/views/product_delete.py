"""Confirmation, then deletion by POST.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.urls import reverse_lazy
from django.views.generic import DeleteView

from apps.catalog.models import Product
from apps.core.mixins import ModalDeleteMixin, StaffRequiredMixin


class ProductDeleteView(StaffRequiredMixin, ModalDeleteMixin, DeleteView):
    """Confirmation, then deletion by POST.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    model = Product
    success_url = reverse_lazy("products_index")
    modal_title = "Delete product"
    success_message = "The product has been deleted."
    protected_message = "This product has been ordered and cannot be deleted. Deactivate it instead."
