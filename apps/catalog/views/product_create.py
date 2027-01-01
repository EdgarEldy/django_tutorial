"""Creation form.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.urls import reverse_lazy
from django.views.generic import CreateView

from apps.catalog.forms import ProductForm
from apps.catalog.models import Product
from apps.core.mixins import ModalFormMixin, StaffRequiredMixin


class ProductCreateView(StaffRequiredMixin, ModalFormMixin, CreateView):
    """Creation form.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    model = Product
    form_class = ProductForm
    success_url = reverse_lazy("products_index")
    modal_title = "Create product"
    submit_label = "Create"
    success_message = "The product has been created."
