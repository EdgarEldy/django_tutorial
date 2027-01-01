"""Orders and their lines.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
import uuid

from django.conf import settings
from django.contrib.contenttypes.fields import GenericRelation
from django.db import models
from django.urls import reverse
from django.utils.translation import gettext_lazy as _

from apps.catalog.models import Product
from apps.core.models import HistoryEntry, TimeStampedModel
from apps.customers.models import Customer


class Order(TimeStampedModel):
    """A purchase of one customer. Written through `apps.orders.services`.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    class Status(models.TextChoices):
        """Life of an order."""

        PENDING = "PENDING", _("Pending")
        CONFIRMED = "CONFIRMED", _("Confirmed")
        CANCELLED = "CANCELLED", _("Cancelled")

    # Any transition that is not listed is refused.
    TRANSITIONS = {
        Status.PENDING: {Status.CONFIRMED, Status.CANCELLED},
        Status.CONFIRMED: {Status.CANCELLED},
        Status.CANCELLED: set(),
    }

    customer = models.ForeignKey(Customer, verbose_name=_("customer"), on_delete=models.PROTECT, related_name="orders")
    order_number = models.UUIDField(_("order number"), default=uuid.uuid4, unique=True, editable=False)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="orders"
    )
    status = models.CharField(_("status"), max_length=10, choices=Status, default=Status.PENDING)
    total_amount = models.DecimalField(_("total"), max_digits=12, decimal_places=2, default=0)
    history = GenericRelation(HistoryEntry)

    class Meta:
        ordering = ["-created_at", "-pk"]
        verbose_name = _("order")
        verbose_name_plural = _("orders")
        indexes = [models.Index(fields=["status", "created_at"], name="orders_order_status_idx")]

    def __str__(self):
        """Short form of the order number."""
        return f"#{str(self.order_number)[:8]}"

    def get_absolute_url(self):
        """Page of the order."""
        return reverse("orders_detail", args=[self.pk])

    @property
    def is_pending(self):
        """Only a pending order can be changed or deleted."""
        return self.status == self.Status.PENDING

    def can_become(self, status):
        """Tell whether the transition is allowed."""
        return status in self.TRANSITIONS[self.Status(self.status)]

    @property
    def can_be_cancelled(self):
        """Used by the templates."""
        return self.can_become(self.Status.CANCELLED)


class OrderItem(TimeStampedModel):
    """One product of an order, with the price it had when it was ordered.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, verbose_name=_("product"), on_delete=models.PROTECT, related_name="order_items")
    quantity = models.PositiveIntegerField(_("quantity"))
    unit_price = models.DecimalField(_("unit price"), max_digits=12, decimal_places=2)

    class Meta:
        ordering = ["pk"]
        verbose_name = _("order line")
        verbose_name_plural = _("order lines")
        constraints = [
            models.CheckConstraint(condition=models.Q(quantity__gte=1), name="orders_item_quantity_positive"),
            models.UniqueConstraint(
                fields=["order", "product"],
                name="orders_item_product_once",
                violation_error_message=_("Each product appears once in an order."),
            ),
        ]

    def __str__(self):
        """Quantity and product."""
        return f"{self.quantity} x {self.product}"

    @property
    def subtotal(self):
        """Price of the line."""
        return self.quantity * self.unit_price


class PendingOrderManager(models.Manager):
    """Only the orders still open.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def get_queryset(self):
        """Filter on the status."""
        return super().get_queryset().filter(status=Order.Status.PENDING)


class PendingOrder(Order):
    """Proxy of `Order`: same table, its own list in the admin.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    objects = PendingOrderManager()

    class Meta:
        proxy = True
        verbose_name = _("pending order")
        verbose_name_plural = _("pending orders")
