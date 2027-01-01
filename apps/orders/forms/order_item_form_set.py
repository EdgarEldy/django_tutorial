"""`OrderItemFormSet`.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django import forms

from apps.orders.forms.order_item_form import OrderItemForm
from apps.orders.models import Order, OrderItem


OrderItemFormSet = forms.inlineformset_factory(
    Order, OrderItem, form=OrderItemForm, extra=0, min_num=1, validate_min=True, max_num=50, validate_max=True
)
