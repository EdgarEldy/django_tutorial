"""Queries on products.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from decimal import Decimal

from django.contrib.postgres.search import SearchQuery
from django.db import models
from django.db.models.functions import Now, Rank, Round


class ProductQuerySet(models.QuerySet):
    """Queries on products.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    ORDERINGS = {
        "name": ("product_name", "pk"),
        "-name": ("-product_name", "-pk"),
        "price": ("unit_price", "pk"),
        "-price": ("-unit_price", "-pk"),
    }

    def visible_to(self, user):
        """Everyone sees active products; those who may change them see them all."""
        return self if user.has_perm("catalog.change_product") else self.filter(active=True)

    def filtered(self, category=None, name="", q="", min_price=None, max_price=None, ordering=""):
        """Apply the criteria that are given, then the requested order."""
        criteria = models.Q()
        if category is not None:
            criteria &= models.Q(category=category)
        if name:
            criteria &= models.Q(product_name__icontains=name)
        if q:
            criteria &= models.Q(search_document=SearchQuery(q, config="english", search_type="websearch"))
        if min_price is not None:
            criteria &= models.Q(unit_price__gte=min_price)
        if max_price is not None:
            criteria &= models.Q(unit_price__lte=max_price)
        return self.filter(criteria).order_by(*self.ORDERINGS.get(ordering, self.ORDERINGS["name"]))

    def with_price_rank(self):
        """Rank each product by price inside its category, with a window function."""
        return self.annotate(
            price_rank=models.Window(
                expression=Rank(),
                partition_by=[models.F("category")],
                order_by=models.F("unit_price").desc(),
            )
        )

    def statistics(self):
        """Number and average price of the products of the queryset."""
        return self.aggregate(total=models.Count("pk"), average=Round(models.Avg("unit_price"), 2))

    def raise_prices(self, percent):
        """Change every price in one UPDATE, computed by the database."""
        factor = 1 + Decimal(percent) / 100
        # `update` skips `auto_now`: set the date the conditional requests rely on.
        return self.update(unit_price=Round(models.F("unit_price") * factor, 2), updated_at=Now())
