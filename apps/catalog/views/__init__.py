"""Pages of the categories and the products.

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
from apps.catalog.views.category_detail import CategoryDetailView
from apps.catalog.views.product_list import ProductListView
from apps.catalog.views.product_detail import ProductDetailView
from apps.catalog.views.datasheet_response import datasheet_response
from apps.catalog.views.product_datasheet import product_datasheet
from apps.catalog.views.shared_datasheet import shared_datasheet
from apps.catalog.views.datasheet_link import DatasheetLinkView
from apps.catalog.views.product_create import ProductCreateView
from apps.catalog.views.product_update import ProductUpdateView
from apps.catalog.views.product_delete import ProductDeleteView

__all__ = [
    "CategoryListView",
    "CategoryCreateView",
    "CategoryUpdateView",
    "CategoryDeleteView",
    "Echo",
    "export_categories",
    "CategoryDetailView",
    "ProductListView",
    "ProductDetailView",
    "datasheet_response",
    "product_datasheet",
    "shared_datasheet",
    "DatasheetLinkView",
    "ProductCreateView",
    "ProductUpdateView",
    "ProductDeleteView",
]
