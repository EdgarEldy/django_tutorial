"""Pages of the categories.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from apps.catalog.views.category_list import CategoryListView
from apps.catalog.views.category_create import CategoryCreateView
from apps.catalog.views.category_update import CategoryUpdateView
from apps.catalog.views.category_delete import CategoryDeleteView
from apps.catalog.views.echo import Echo
from apps.catalog.views.export_categories import export_categories

__all__ = [
    "CategoryListView",
    "CategoryCreateView",
    "CategoryUpdateView",
    "CategoryDeleteView",
    "Echo",
    "export_categories",
]
