"""Signals sent by the orders application.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.dispatch import Signal

# Sent inside the transaction that confirms an order, with `order`.
order_confirmed = Signal()
