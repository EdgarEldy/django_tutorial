"""Check the lines and lock their products, in a stable order to avoid deadlocks.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

from apps.catalog.models import Product
from apps.orders.services.refuse_inactive import _refuse_inactive


MAX_QUANTITY = 10_000


def _locked_products(lines):
    """Check the lines and lock their products, in a stable order to avoid deadlocks."""
    if not lines:
        raise ValidationError(_("An order needs at least one line."), code="empty_order")
    if any(not 1 <= quantity <= MAX_QUANTITY for _product, quantity in lines):
        raise ValidationError(_("A quantity must be between 1 and 10000."), code="bad_quantity")
    ids = [product.pk for product, _quantity in lines]
    if len(set(ids)) != len(ids):
        raise ValidationError(_("Each product appears once in an order."), code="duplicate_product")
    products = Product.objects.select_for_update().filter(pk__in=ids).order_by("pk")
    found = {product.pk: product for product in products}
    if len(found) != len(ids):
        raise ValidationError(_("A product of the order no longer exists."), code="missing_product")
    _refuse_inactive(found.values())
    return found
