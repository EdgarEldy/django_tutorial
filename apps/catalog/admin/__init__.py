"""Back office of the catalogue.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from apps.catalog.admin.category_admin import CategoryAdmin
from apps.catalog.admin.product_admin import ProductAdmin

__all__ = [
    "CategoryAdmin",
    "ProductAdmin",
]
