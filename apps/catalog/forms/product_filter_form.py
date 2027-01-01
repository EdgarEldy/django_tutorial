"""Criteria of the product list, read from the query string.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django import forms

from apps.catalog.models import Category


class ProductFilterForm(forms.Form):
    """Criteria of the product list, read from the query string.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    category = forms.ModelChoiceField(Category.objects.all(), required=False, empty_label="All categories")
    name = forms.CharField(required=False, max_length=255)
    q = forms.CharField(required=False, max_length=255, label="Words")
    min_price = forms.DecimalField(required=False, min_value=0, max_digits=12, decimal_places=2)
    max_price = forms.DecimalField(required=False, min_value=0, max_digits=12, decimal_places=2)
    ordering = forms.ChoiceField(
        required=False,
        choices=[
            ("name", "Name, A to Z"),
            ("-name", "Name, Z to A"),
            ("price", "Price, low to high"),
            ("-price", "Price, high to low"),
        ],
    )

    def clean(self):
        """The price range must not be inverted."""
        data = super().clean()
        low, high = data.get("min_price"), data.get("max_price")
        if low is not None and high is not None and low > high:
            self.add_error("max_price", "The maximum is lower than the minimum.")
        return data
