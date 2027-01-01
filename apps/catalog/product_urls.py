"""Routes under /products/.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.urls import path

from apps.catalog import views

urlpatterns = [
    path("", views.ProductListView.as_view(), name="products_index"),
    path("add/", views.ProductCreateView.as_view(), name="products_add"),
    path("<int:pk>/", views.ProductDetailView.as_view(), name="products_detail"),
    path("<int:pk>/datasheet/", views.product_datasheet, name="products_datasheet"),
    path("<int:pk>/datasheet/link/", views.DatasheetLinkView.as_view(), name="products_datasheet_link"),
    path("shared-datasheet/<str:token>/", views.shared_datasheet, name="products_shared_datasheet"),
    path("<int:pk>/edit/", views.ProductUpdateView.as_view(), name="products_edit"),
    path("<int:pk>/delete/", views.ProductDeleteView.as_view(), name="products_delete"),
]
