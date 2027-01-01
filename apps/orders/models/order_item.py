"""One product of an order, with the price it had when it was ordered.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.db import models
from django.utils.translation import gettext_lazy as _

from apps.catalog.models import Product
from apps.core.models import TimeStampedModel
from apps.orders.models.order import Order


class OrderItem(TimeStampedModel):
    """One product of an order, with the price it had when it was ordered.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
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
