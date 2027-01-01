"""One line: a product and a quantity.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django import forms
from django.db.models import Q
from django.utils.translation import gettext_lazy as _

from apps.catalog.models import Product
from apps.orders.forms.product_choice_field import ProductChoiceField
from apps.orders.models import OrderItem
from apps.orders.services import MAX_QUANTITY


class OrderItemForm(forms.ModelForm):
    """One line: a product and a quantity.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    product = ProductChoiceField(Product.objects.none(), label=_("product"))
    quantity = forms.IntegerField(min_value=1, max_value=MAX_QUANTITY, label=_("quantity"))

    class Meta:
        model = OrderItem
        fields = ["product", "quantity"]

    def __init__(self, *args, order=None, **kwargs):
        """Offer the active products, and those already on the order."""
        super().__init__(*args, **kwargs)
        available = Q(active=True)
        if order is not None and order.pk:
            available |= Q(order_items__order=order)
        self.fields["product"].queryset = Product.objects.filter(available).distinct().order_by("product_name")

    def _get_validation_exclusions(self):
        """Do not compare a line with the stored ones: saving replaces them all.

        Without this, swapping two products would be reported as a duplicate.
        Duplicates among the submitted lines are refused by the service.
        """
        return super()._get_validation_exclusions() | {"order"}
