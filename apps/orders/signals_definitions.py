"""Signals sent by the orders application.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.dispatch import Signal

# Sent inside the transaction that confirms an order, with `order`.
order_confirmed = Signal()
