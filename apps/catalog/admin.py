"""Back office of the catalogue.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib import admin
from django.utils.translation import gettext_lazy as _

from apps.catalog import caching
from apps.catalog.models import Category, Product


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """List and search categories.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    list_display = ["category_name", "created_at", "updated_at"]
    search_fields = ["category_name"]


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    """Filter, search and reprice products.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    list_display = ["product_name", "category", "unit_price", "active"]
    list_filter = ["active", "category"]
    list_select_related = ["category"]
    search_fields = ["product_name", "description"]
    actions = ["raise_prices_by_ten_percent"]

    @admin.action(description=_("Raise the price by 10 %%"), permissions=["change"])
    def raise_prices_by_ten_percent(self, request, queryset):
        """A bulk update sends no signal: invalidate the cache here."""
        ids = list(queryset.values_list("pk", flat=True))
        count = queryset.raise_prices(10)
        caching.invalidate(ids)
        self.message_user(request, f"{count} prices raised.")
