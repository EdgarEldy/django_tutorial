"""Edit form.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.auth.mixins import PermissionRequiredMixin
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _
from django.views.generic import UpdateView

from apps.core.mixins import ModalFormMixin
from apps.customers.forms import CustomerForm
from apps.customers.models import Customer


class CustomerUpdateView(PermissionRequiredMixin, ModalFormMixin, UpdateView):
    """Edit form.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    permission_required = "customers.change_customer"
    model = Customer
    form_class = CustomerForm
    success_url = reverse_lazy("customers_index")
    modal_title = _("Edit customer")
    submit_label = _("Save changes")
    success_message = _("The customer has been updated.")
