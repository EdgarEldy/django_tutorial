"""A family of products.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.db import models
from django.db.models.functions import Lower
from django.urls import reverse
from django.utils.translation import gettext_lazy as _

from apps.catalog.managers import CategoryQuerySet
from apps.core.models import TimeStampedModel


class Category(TimeStampedModel):
    """A family of products.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    category_name = models.CharField(_("category name"), max_length=255)

    objects = CategoryQuerySet.as_manager()

    class Meta:
        ordering = ["category_name"]
        verbose_name = _("category")
        verbose_name_plural = _("categories")
        permissions = [("export_category", "Can export categories")]
        constraints = [
            models.UniqueConstraint(
                Lower("category_name"),
                name="catalog_category_name_ci",
                violation_error_message=_("Category with this category name already exists."),
            ),
        ]

    def __str__(self):
        """The name identifies a category for people."""
        return self.category_name

    def get_absolute_url(self):
        """Page of the category and its products."""
        return reverse("categories_detail", args=[self.pk])
