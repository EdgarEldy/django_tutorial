"""Edit form.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _
from django.views.generic import UpdateView

from apps.catalog.forms import ProductForm
from apps.catalog.models import Product
from apps.core.mixins import ModalFormMixin, StaffRequiredMixin


class ProductUpdateView(StaffRequiredMixin, ModalFormMixin, UpdateView):
    """Edit form.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    model = Product
    form_class = ProductForm
    success_url = reverse_lazy("products_index")
    modal_title = _("Edit product")
    submit_label = _("Save changes")
    success_message = _("The product has been updated.")
