"""Reactions to changes of the orders.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from apps.orders.signals.record_creation import record_creation
from apps.orders.signals.email_confirmation import email_confirmation
from apps.orders.signals.forget_dashboard import forget_dashboard

__all__ = [
    "record_creation",
    "email_confirmation",
    "forget_dashboard",
]
