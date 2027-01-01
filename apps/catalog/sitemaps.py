"""Sitemap of the public product pages.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.sitemaps import Sitemap

from apps.catalog.models import Product


class ProductSitemap(Sitemap):
    """One entry per active product.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    changefreq = "weekly"

    def items(self):
        """Active products only."""
        return Product.objects.filter(active=True).order_by("pk")

    def lastmod(self, product):
        """Date of the last change."""
        return product.updated_at
