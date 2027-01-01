"""Routes under /customers/.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.urls import path

from apps.customers import views

urlpatterns = [
    path("", views.CustomerListView.as_view(), name="customers_index"),
    path("add/", views.CustomerCreateView.as_view(), name="customers_add"),
    path("<int:pk>/", views.CustomerDetailView.as_view(), name="customers_detail"),
    path("<int:pk>/edit/", views.CustomerUpdateView.as_view(), name="customers_edit"),
    path("<int:pk>/delete/", views.CustomerDeleteView.as_view(), name="customers_delete"),
]
