"""The order itself: only its customer is chosen.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django import forms

from apps.orders.models import Order


class OrderForm(forms.ModelForm):
    """The order itself: only its customer is chosen.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    class Meta:
        model = Order
        fields = ["customer"]
