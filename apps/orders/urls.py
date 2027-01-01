"""Routes under /orders/.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.urls import path

from apps.orders import views

urlpatterns = [
    path("", views.OrderListView.as_view(), name="orders_index"),
    path("summary/", views.summary, name="orders_summary"),
    path("add/", views.OrderCreateView.as_view(), name="orders_add"),
    path("<int:pk>/", views.OrderDetailView.as_view(), name="orders_detail"),
    path("<int:pk>/edit/", views.OrderUpdateView.as_view(), name="orders_edit"),
    path("<int:pk>/confirm/", views.confirm, name="orders_confirm"),
    path("<int:pk>/cancel/", views.cancel, name="orders_cancel"),
    path("<int:pk>/delete/", views.OrderDeleteView.as_view(), name="orders_delete"),
]
