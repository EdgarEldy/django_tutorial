"""Confirm several orders; each one has its own savepoint.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.core.exceptions import ValidationError
from django.db import transaction

from apps.orders.services.confirm_order import confirm_order


def confirm_many(orders, author=None):
    """Confirm several orders; each one has its own savepoint.

    A refused order does not undo the others.
    """
    confirmed = refused = 0
    with transaction.atomic():
        for order in orders:
            try:
                with transaction.atomic():
                    confirm_order(order.pk, author)
                confirmed += 1
            except ValidationError:
                refused += 1
    return confirmed, refused
