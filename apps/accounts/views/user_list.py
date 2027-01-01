"""Accounts with their roles and state.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.auth.mixins import PermissionRequiredMixin
from django.db.models import Q
from django.views.generic import ListView

from apps.accounts.selectors import manageable_accounts


class UserListView(PermissionRequiredMixin, ListView):
    """Accounts with their roles and state.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    permission_required = "accounts.view_user"
    context_object_name = "accounts"
    template_name = "accounts/user_list.html"
    paginate_by = 10

    def get_queryset(self):
        """Search by username or email."""
        accounts = manageable_accounts(self.request.user).prefetch_related("groups")
        term = self.request.GET.get("search", "").replace("\x00", "").strip()
        if term:
            accounts = accounts.filter(Q(username__icontains=term) | Q(email__icontains=term))
        return accounts

    def get_context_data(self, **kwargs):
        """Keep the term in the search field."""
        return super().get_context_data(search=self.request.GET.get("search", "").strip(), **kwargs)
