"""Edit form.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _
from django.views.generic import UpdateView

from apps.catalog.forms import CategoryForm
from apps.catalog.models import Category
from apps.core.mixins import ModalFormMixin, StaffRequiredMixin


class CategoryUpdateView(StaffRequiredMixin, ModalFormMixin, UpdateView):
    """Edit form.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    model = Category
    form_class = CategoryForm
    success_url = reverse_lazy("categories_index")
    modal_title = _("Edit category")
    submit_label = _("Save changes")
    success_message = _("The category has been updated.")
