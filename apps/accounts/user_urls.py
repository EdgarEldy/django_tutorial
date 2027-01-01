"""Routes of the user management.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.urls import path

from apps.accounts import views

urlpatterns = [
    path("users/", views.UserListView.as_view(), name="users_index"),
    path("users/<int:pk>/edit/", views.UserUpdateView.as_view(), name="users_edit"),
    path("users/<int:pk>/delete/", views.UserDeleteView.as_view(), name="users_delete"),
    path("users/<int:pk>/lock/", views.UserLockView.as_view(), name="users_lock"),
    path("users/<int:pk>/unlock/", views.UserUnlockView.as_view(), name="users_unlock"),
]
