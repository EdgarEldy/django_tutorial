"""Confirmation, then deletion by POST.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.auth.mixins import PermissionRequiredMixin
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _
from django.views.generic import DeleteView

from apps.catalog.models import Product
from apps.core.mixins import ModalDeleteMixin


class ProductDeleteView(PermissionRequiredMixin, ModalDeleteMixin, DeleteView):
    """Confirmation, then deletion by POST.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    permission_required = "catalog.delete_product"
    model = Product
    success_url = reverse_lazy("products_index")
    modal_title = _("Delete product")
    success_message = _("The product has been deleted.")
    protected_message = _("This product has been ordered and cannot be deleted. Deactivate it instead.")
