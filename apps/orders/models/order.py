"""A purchase of one customer. Written through `apps.orders.services`.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
import uuid

from django.conf import settings
from django.contrib.contenttypes.fields import GenericRelation
from django.db import models
from django.urls import reverse
from django.utils.translation import gettext_lazy as _

from apps.core.models import HistoryEntry, TimeStampedModel
from apps.customers.models import Customer


class Order(TimeStampedModel):
    """A purchase of one customer. Written through `apps.orders.services`.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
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
        permissions = [("confirm_order", "Can confirm orders"), ("cancel_order", "Can cancel orders")]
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

    @property
    def total_quantity(self):
        """Number of articles of all the lines."""
        return sum(item.quantity for item in self.items.all())

    def can_become(self, status):
        """Tell whether the transition is allowed."""
        return status in self.TRANSITIONS[self.Status(self.status)]

    @property
    def can_be_cancelled(self):
        """Used by the templates."""
        return self.can_become(self.Status.CANCELLED)
