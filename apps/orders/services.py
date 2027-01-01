"""Writes on orders and their business rules, each in one transaction.

Rows are locked with `select_for_update`, so that two requests cannot apply a
transition twice under PostgreSQL's READ COMMITTED isolation.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils.translation import gettext_lazy as _

from apps.catalog.models import Product
from apps.core.history import record
from apps.core.models import HistoryEntry
from apps.orders.models import Order, OrderItem
from apps.orders.signals_definitions import order_confirmed

MAX_QUANTITY = 10_000
MAX_TOTAL = Decimal("9999999999.99")


def _lock(order_id):
    """Read an order again, locked until the end of the transaction."""
    try:
        return Order.objects.select_for_update().get(pk=order_id)
    except Order.DoesNotExist as error:
        raise ValidationError(_("This order no longer exists."), code="not_found") from error


def _require_pending(order):
    """A confirmed order is cancelled, never changed or erased."""
    if not order.is_pending:
        raise ValidationError(_("Only a pending order can be changed or deleted."), code="not_pending")


def _refuse_inactive(products):
    """Name the inactive products, so that the user knows which lines to remove."""
    names = ", ".join(sorted(product.product_name for product in products if not product.active))
    if names:
        raise ValidationError(
            _("An inactive product cannot be ordered: %(names)s."),
            code="inactive_product",
            params={"names": names},
        )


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


def _transition(order_id, target, action, author):
    """Apply an allowed change of status."""
    order = _lock(order_id)
    if not order.can_become(target):
        raise ValidationError(_("This change of status is not allowed."), code="bad_transition")
    order.status = target
    order.save(update_fields=["status", "updated_at"])
    record(order, action, author)
    return order


@transaction.atomic
def confirm_order(order_id, author=None):
    """Confirm a pending order; receivers of `order_confirmed` are told."""
    # Lock the order, then its products, before checking: neither can change meanwhile.
    _lock(order_id)
    ids = OrderItem.objects.filter(order_id=order_id).values("product_id")
    _refuse_inactive(Product.objects.select_for_update().filter(pk__in=ids).order_by("pk"))
    order = _transition(order_id, Order.Status.CONFIRMED, HistoryEntry.Action.CONFIRMED, author)
    order_confirmed.send(sender=Order, order=order)
    return order


@transaction.atomic
def cancel_order(order_id, author=None):
    """Cancel a pending or confirmed order."""
    return _transition(order_id, Order.Status.CANCELLED, HistoryEntry.Action.CANCELLED, author)


@transaction.atomic
def delete_order(order_id):
    """Erase a pending order with its lines."""
    order = _lock(order_id)
    _require_pending(order)
    order.delete()


def confirm_many(orders, author=None):
    """Confirm several orders; each one has its own savepoint.

    A refused order does not undo the others.
    """
    confirmed = refused = 0
    with transaction.atomic():
        for order in orders:
            try:
                with transaction.atomic():
                    confirm_order(order.pk, author)
                confirmed += 1
            except ValidationError:
                refused += 1
    return confirmed, refused
