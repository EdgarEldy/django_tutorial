"""New order.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.utils.translation import gettext_lazy as _
from django.views.generic import CreateView

from apps.orders.views.order_form_mixin import OrderFormMixin


class OrderCreateView(OrderFormMixin, CreateView):
    """New order.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    modal_title = _("Create order")
    submit_label = _("Create")
    success_message = _("The order has been created.")
