"""Criteria of the order list.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django import forms
from django.utils.translation import gettext_lazy as _

from apps.catalog.models import Product
from apps.customers.models import Customer
from apps.orders.models import Order


class OrderFilterForm(forms.Form):
    """Criteria of the order list.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    customer = forms.ModelChoiceField(
        Customer.objects.all(), required=False, empty_label=_("All customers"), label=_("customer")
    )
    product = forms.ModelChoiceField(
        Product.objects.order_by("product_name"), required=False, empty_label=_("All products"), label=_("product")
    )
    status = forms.ChoiceField(
        required=False, label=_("status"), choices=[("", _("All statuses")), *Order.Status.choices]
    )

    def __init__(self, *args, user, **kwargs):
        """The customer list is only offered to those who may read customers."""
        super().__init__(*args, **kwargs)
        if not user.has_perm("customers.view_customer"):
            del self.fields["customer"]
