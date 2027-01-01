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

from apps.core.mixins import ModalDeleteMixin
from apps.customers.models import Customer


class CustomerDeleteView(PermissionRequiredMixin, ModalDeleteMixin, DeleteView):
    """Confirmation, then deletion by POST.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    permission_required = "customers.delete_customer"
    model = Customer
    success_url = reverse_lazy("customers_index")
    modal_title = _("Delete customer")
    success_message = _("The customer has been deleted.")
    protected_message = _("This customer has orders and cannot be deleted.")
