"""Create an order, or replace the lines of a pending one.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils.translation import gettext_lazy as _

from apps.core.history import record
from apps.core.models import HistoryEntry
from apps.orders.models import Order, OrderItem
from apps.orders.services.lock import _lock
from apps.orders.services.locked_products import _locked_products
from apps.orders.services.require_pending import _require_pending


MAX_TOTAL = Decimal("9999999999.99")


@transaction.atomic
def save_order(*, customer, lines, author=None, order=None):
    """Create an order, or replace the lines of a pending one.

    `lines` is a list of (product, quantity). Prices come from the database,
    never from the caller; a line that was already there keeps its price.
    """
    products = _locked_products(lines)
    editing = order is not None
    former_prices = {}
    if editing:
        order = _lock(order.pk)
        _require_pending(order)
        former_prices = dict(order.items.values_list("product_id", "unit_price"))
        order.items.all().delete()
        order.customer = customer
    else:
        order = Order.objects.create(customer=customer, created_by=author)
    items = [
        OrderItem(
            order=order,
            product=products[product.pk],
            quantity=quantity,
            unit_price=former_prices.get(product.pk, products[product.pk].unit_price),
        )
        for product, quantity in lines
    ]
    total = sum(item.subtotal for item in items)
    if total > MAX_TOTAL:
        raise ValidationError(_("The total of the order is too large."), code="total_too_large")
    OrderItem.objects.bulk_create(items)
    order.total_amount = total
    order.save()
    if editing:
        record(order, HistoryEntry.Action.UPDATED, author)
    return order
