"""The product as this visitor may see it, loaded once per request.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.shortcuts import get_object_or_404

from apps.catalog.models import Product


def _visible_product(request, pk):
    """The product as this visitor may see it, loaded once per request."""
    if not hasattr(request, "_product"):
        products = Product.objects.visible_to(request.user).select_related("category")
        request._product = get_object_or_404(products, pk=pk)
    return request._product
