"""A person who buys from the store.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.db import models
from django.db.models.functions import Lower
from django.urls import reverse
from django.utils.translation import gettext_lazy as _

from apps.core.models import TimeStampedModel
from apps.customers.fields import TelephoneField
from apps.customers.managers import CustomerQuerySet


class Customer(TimeStampedModel):
    """A person who buys from the store.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    first_name = models.CharField(_("first name"), max_length=255)
    last_name = models.CharField(_("last name"), max_length=255)
    telephone = TelephoneField(_("telephone"))
    email = models.EmailField(_("email address"))
    address = models.CharField(_("address"), max_length=255)

    objects = CustomerQuerySet.as_manager()

    class Meta:
        ordering = ["last_name", "first_name", "pk"]
        verbose_name = _("customer")
        verbose_name_plural = _("customers")
        constraints = [
            models.UniqueConstraint(
                Lower("email"),
                name="customers_customer_email_ci",
                violation_error_message=_("A customer with that email already exists."),
            ),
        ]

    def __str__(self):
        """Full name."""
        return f"{self.first_name} {self.last_name}"

    def get_absolute_url(self):
        """Page of the customer."""
        return reverse("customers_detail", args=[self.pk])
