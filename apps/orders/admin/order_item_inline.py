"""Lines edited inside the order; the price is set by the server.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib import admin
from django.db.models import Q

from apps.catalog.models import Product
from apps.orders.admin.order_item_inline_form_set import OrderItemInlineFormSet
from apps.orders.models import OrderItem


class OrderItemInline(admin.TabularInline):
    """Lines edited inside the order; the price is set by the server.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    model = OrderItem
    formset = OrderItemInlineFormSet
    extra = 0
    min_num = 1
    fields = ["product", "quantity", "unit_price"]
    readonly_fields = ["unit_price"]

    def get_formset(self, request, obj=None, **kwargs):
        """At least one line; active products, and those already on the order."""
        formset = super().get_formset(request, obj, validate_min=True, **kwargs)
        available = Q(active=True)
        if obj is not None:
            available |= Q(order_items__order=obj)
        product = formset.form.base_fields["product"]
        product.queryset = Product.objects.filter(available).distinct().order_by("product_name")
        return formset
