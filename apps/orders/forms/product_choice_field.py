"""Product list showing the current price.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django import forms


class ProductChoiceField(forms.ModelChoiceField):
    """Product list showing the current price.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def label_from_instance(self, product):
        """Name and price."""
        return f"{product.product_name} ({product.unit_price})"
