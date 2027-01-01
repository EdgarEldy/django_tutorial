"""Models of the catalogue.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from apps.catalog.models.category import Category
from apps.catalog.models.product import Product

__all__ = [
    "Category",
    "Product",
]
