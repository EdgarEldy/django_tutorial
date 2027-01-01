"""Reusable queries of the catalogue.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from decimal import Decimal

from django.contrib.postgres.search import SearchQuery
from django.db import models
from django.db.models.functions import Coalesce, Now, Rank, Round


class CategoryQuerySet(models.QuerySet):
    """Queries on categories.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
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


class ProductQuerySet(models.QuerySet):
    """Queries on products.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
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
        """Everyone sees active products; administrators see them all."""
        return self if user.is_staff else self.filter(active=True)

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
