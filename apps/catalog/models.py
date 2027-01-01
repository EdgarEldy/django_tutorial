"""Models of the catalogue.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.postgres.indexes import GinIndex
from django.contrib.postgres.search import SearchVector, SearchVectorField
from django.db import models
from django.db.models.functions import Lower
from django.urls import reverse

from apps.catalog.managers import CategoryQuerySet, ProductQuerySet
from apps.catalog.validators import validate_datasheet, validate_pdf_extension
from apps.core.models import TimeStampedModel


class Category(TimeStampedModel):
    """A family of products.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    category_name = models.CharField("category name", max_length=255)

    objects = CategoryQuerySet.as_manager()

    class Meta:
        ordering = ["category_name"]
        verbose_name_plural = "categories"
        constraints = [
            models.UniqueConstraint(
                Lower("category_name"),
                name="catalog_category_name_ci",
                violation_error_message="Category with this category name already exists.",
            ),
        ]

    def __str__(self):
        """The name identifies a category for people."""
        return self.category_name

    def get_absolute_url(self):
        """Page of the category and its products."""
        return reverse("categories_detail", args=[self.pk])


class Product(TimeStampedModel):
    """An article of one category, withdrawn with `active` rather than deleted.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="products")
    product_name = models.CharField("product name", max_length=255)
    unit_price = models.DecimalField("unit price", max_digits=12, decimal_places=2)
    description = models.CharField(max_length=500, blank=True)
    active = models.BooleanField(default=True)
    datasheet = models.FileField(
        upload_to="datasheets/",
        blank=True,
        validators=[validate_pdf_extension, validate_datasheet],
        help_text="PDF, 2 MB at most.",
    )
    # Computed and stored by PostgreSQL, then indexed for the full-text search.
    search_document = models.GeneratedField(
        expression=SearchVector("product_name", "description", config="english"),
        output_field=SearchVectorField(),
        db_persist=True,
    )

    objects = ProductQuerySet.as_manager()

    class Meta:
        ordering = ["product_name"]
        indexes = [
            models.Index(fields=["unit_price"], name="catalog_product_price_idx"),
            GinIndex(fields=["search_document"], name="catalog_product_search_idx"),
        ]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(unit_price__gt=0),
                name="catalog_product_price_positive",
                violation_error_message="The unit price must be greater than 0.",
            ),
            models.UniqueConstraint(
                Lower("product_name"),
                "category",
                name="catalog_product_name_ci",
                violation_error_message="This category already has a product with that name.",
            ),
        ]

    def __str__(self):
        """The name identifies a product for people."""
        return self.product_name

    def get_absolute_url(self):
        """Public page of the product."""
        return reverse("products_detail", args=[self.pk])
