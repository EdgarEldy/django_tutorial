"""Writes on orders and their business rules, each in one transaction.

Rows are locked with `select_for_update`, so that two requests cannot apply a
transition twice under PostgreSQL's READ COMMITTED isolation.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from apps.orders.services.locked_products import MAX_QUANTITY
from apps.orders.services.save_order import MAX_TOTAL, save_order
from apps.orders.services.confirm_order import confirm_order
from apps.orders.services.cancel_order import cancel_order
from apps.orders.services.delete_order import delete_order
from apps.orders.services.confirm_many import confirm_many

__all__ = [
    "MAX_QUANTITY",
    "MAX_TOTAL",
    "save_order",
    "confirm_order",
    "cancel_order",
    "delete_order",
    "confirm_many",
]
