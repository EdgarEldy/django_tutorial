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

from apps.catalog.models import Category
from apps.core.mixins import ModalDeleteMixin


class CategoryDeleteView(PermissionRequiredMixin, ModalDeleteMixin, DeleteView):
    """Confirmation, then deletion by POST.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    permission_required = "catalog.delete_category"
    model = Category
    success_url = reverse_lazy("categories_index")
    modal_title = _("Delete category")
    success_message = _("The category has been deleted.")
    protected_message = _("This category still has products and cannot be deleted.")
