"""New order. Choosing the customer reads the customer list.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.utils.translation import gettext_lazy as _
from django.views.generic import CreateView

from apps.orders.views.order_form_mixin import OrderFormMixin


class OrderCreateView(OrderFormMixin, CreateView):
    """New order. Choosing the customer reads the customer list.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    permission_required = ["orders.add_order", "customers.view_customer"]
    modal_title = _("Create order")
    submit_label = _("Create")
    success_message = _("The order has been created.")
