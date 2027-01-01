"""Permissions a role can receive.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.auth.mixins import PermissionRequiredMixin
from django.views.generic import ListView

from apps.accounts import roles


class PermissionListView(PermissionRequiredMixin, ListView):
    """Permissions a role can receive.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    permission_required = "auth.view_group"
    context_object_name = "permissions"
    template_name = "accounts/permission_list.html"

    def get_queryset(self):
        """Only the managed models."""
        return roles.managed_permissions()

    def get_context_data(self, **kwargs):
        """Name the action of each permission: the first word of its codename."""
        context = super().get_context_data(**kwargs)
        for permission in context["permissions"]:
            permission.action = permission.codename.split("_", 1)[0]
        return context
