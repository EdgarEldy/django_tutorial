"""Routes under /categories/.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.urls import path

from apps.catalog import views

urlpatterns = [
    path("", views.CategoryListView.as_view(), name="categories_index"),
    path("add/", views.CategoryCreateView.as_view(), name="categories_add"),
    path("<int:pk>/", views.CategoryDetailView.as_view(), name="categories_detail"),
    path("export/", views.export_categories, name="categories_export"),
    path("<int:pk>/edit/", views.CategoryUpdateView.as_view(), name="categories_edit"),
    path("<int:pk>/delete/", views.CategoryDeleteView.as_view(), name="categories_delete"),
]
