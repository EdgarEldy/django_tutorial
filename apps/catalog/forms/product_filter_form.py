"""Criteria of the product list, read from the query string.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django import forms
from django.utils.translation import gettext_lazy as _

from apps.catalog.models import Category


class ProductFilterForm(forms.Form):
    """Criteria of the product list, read from the query string.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    category = forms.ModelChoiceField(Category.objects.all(), required=False, empty_label=_("All categories"), label=_("Category"))
    name = forms.CharField(required=False, max_length=255, label=_("Name"))
    q = forms.CharField(required=False, max_length=255, label=_("Words"))
    min_price = forms.DecimalField(label=_("Minimum price"), required=False, min_value=0, max_digits=12, decimal_places=2)
    max_price = forms.DecimalField(label=_("Maximum price"), required=False, min_value=0, max_digits=12, decimal_places=2)
    ordering = forms.ChoiceField(
        label=_("Order"),
        required=False,
        choices=[
            ("name", _("Name, A to Z")),
            ("-name", _("Name, Z to A")),
            ("price", _("Price, low to high")),
            ("-price", _("Price, high to low")),
        ],
    )

    def clean(self):
        """The price range must not be inverted."""
        data = super().clean()
        low, high = data.get("min_price"), data.get("max_price")
        if low is not None and high is not None and low > high:
            self.add_error("max_price", _("The maximum is lower than the minimum."))
        return data
