"""Creation form.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _
from django.views.generic import CreateView

from apps.core.mixins import ModalFormMixin, StaffRequiredMixin
from apps.customers.forms import CustomerForm
from apps.customers.models import Customer


class CustomerCreateView(StaffRequiredMixin, ModalFormMixin, CreateView):
    """Creation form.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    model = Customer
    form_class = CustomerForm
    success_url = reverse_lazy("customers_index")
    modal_title = _("Create customer")
    submit_label = _("Create")
    success_message = _("The customer has been created.")
