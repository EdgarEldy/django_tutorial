"""Messages sent to customers.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.translation import gettext as _

from apps.orders.models import Order


def send_confirmation(order_id):
    """Tell the customer that the order is confirmed."""
    order = Order.objects.select_related("customer").prefetch_related("items__product").get(pk=order_id)
    send_mail(
        _("Your order %(number)s is confirmed") % {"number": order},
        render_to_string("orders/confirmation_email.txt", {"order": order}),
        None,
        [order.customer.email],
    )
