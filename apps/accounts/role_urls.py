"""Routes of the roles and permissions.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.urls import path

from apps.accounts import views

urlpatterns = [
    path("roles/", views.RoleListView.as_view(), name="roles_index"),
    path("roles/add/", views.RoleCreateView.as_view(), name="roles_add"),
    path("roles/<int:pk>/", views.RoleDetailView.as_view(), name="roles_detail"),
    path("roles/<int:pk>/edit/", views.RoleUpdateView.as_view(), name="roles_edit"),
    path("roles/<int:pk>/delete/", views.RoleDeleteView.as_view(), name="roles_delete"),
    path("permissions/", views.PermissionListView.as_view(), name="permissions_index"),
]
