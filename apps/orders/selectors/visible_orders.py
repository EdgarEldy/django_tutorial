"""Object-level rule: every order with `view_order`, else only one's own.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from apps.orders.models import Order


def visible_orders(user):
    """Object-level rule: every order with `view_order`, else only one's own."""
    if user.has_perm("orders.view_order"):
        return Order.objects.all()
    return Order.objects.filter(created_by=user)
