"""Queries on categories.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from decimal import Decimal

from django.db import models
from django.db.models.functions import Coalesce


class CategoryQuerySet(models.QuerySet):
    """Queries on categories.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def search(self, term):
        """Categories whose name contains the term; all of them when it is empty."""
        term = term.replace("\x00", "").strip()
        return self.filter(category_name__icontains=term) if term else self

    def with_product_count(self, only_active=False):
        """Add to each category the number and total price of its products.

        Visitors get `only_active`: figures must not reveal a withdrawn product.
        """
        counted = models.Q(products__active=True) if only_active else None
        money = models.DecimalField(max_digits=14, decimal_places=2)
        total = models.Sum("products__unit_price", filter=counted)
        return self.annotate(
            product_count=models.Count("products", filter=counted),
            product_value=Coalesce(total, Decimal("0"), output_field=money),
        )

    def with_top_product(self):
        """Add the name of the most expensive active product of each category."""
        from apps.catalog.models import Product

        best = Product.objects.filter(category=models.OuterRef("pk"), active=True).order_by("-unit_price", "pk")
        return self.annotate(top_product=models.Subquery(best.values("product_name")[:1]))
