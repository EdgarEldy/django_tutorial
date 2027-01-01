"""Roles with their permissions and number of members.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.auth.mixins import PermissionRequiredMixin
from django.contrib.auth.models import Group
from django.db.models import Count
from django.views.generic import ListView

from apps.accounts import roles


class RoleListView(PermissionRequiredMixin, ListView):
    """Roles with their permissions and number of members.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    permission_required = "auth.view_group"
    context_object_name = "roles"
    template_name = "accounts/role_list.html"
    paginate_by = 10

    def get_queryset(self):
        """Count the members in the same query and fetch the permissions in one more."""
        return Group.objects.annotate(user_count=Count("user")).prefetch_related("permissions").order_by("name")

    def get_context_data(self, **kwargs):
        """The built-in roles cannot be deleted."""
        return super().get_context_data(system_roles=roles.SYSTEM_ROLES, **kwargs)
