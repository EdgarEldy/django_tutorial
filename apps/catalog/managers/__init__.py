"""Reusable queries of the catalogue.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from apps.catalog.managers.category_query_set import CategoryQuerySet
from apps.catalog.managers.product_query_set import ProductQuerySet

__all__ = [
    "CategoryQuerySet",
    "ProductQuerySet",
]
