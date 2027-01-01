"""Keep the cache and the uploaded files in step with the products.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from apps.catalog.signals.forget_cached_product import forget_cached_product
from apps.catalog.signals.delete_replaced_datasheet import delete_replaced_datasheet
from apps.catalog.signals.delete_datasheet import delete_datasheet

__all__ = [
    "forget_cached_product",
    "delete_replaced_datasheet",
    "delete_datasheet",
]
