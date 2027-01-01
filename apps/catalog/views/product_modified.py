"""Latest change of the product or of its category.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from apps.catalog.views.visible_product import _visible_product


def _product_modified(request, pk):
    """Latest change of the product or of its category."""
    product = _visible_product(request, pk)
    return max(product.updated_at, product.category.updated_at)
