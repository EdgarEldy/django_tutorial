"""Syndication feed of the newest products.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.syndication.views import Feed
from django.urls import reverse_lazy

from apps.catalog.models import Product


class NewProductsFeed(Feed):
    """The twenty latest active products.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    title = "ShopAdmin - new products"
    link = reverse_lazy("products_index")
    description = "The latest products of the catalogue."

    def items(self):
        """Newest first."""
        return Product.objects.filter(active=True).order_by("-created_at", "-pk")[:20]

    def item_title(self, item):
        """Name of the product."""
        return item.product_name

    def item_description(self, item):
        """Its description."""
        return item.description

    def item_pubdate(self, item):
        """Date of creation."""
        return item.created_at
