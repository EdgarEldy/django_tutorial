"""Send the message only once the confirmation is committed.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.db import transaction
from django.dispatch import receiver

from apps.orders.emails import send_confirmation
from apps.orders.signals_definitions import order_confirmed


@receiver(order_confirmed)
def email_confirmation(sender, order, **kwargs):
    """Send the message only once the confirmation is committed.

    `robust` keeps a mail failure from turning a saved confirmation into an error.
    """
    pk = order.pk
    transaction.on_commit(lambda: send_confirmation(pk), robust=True)
