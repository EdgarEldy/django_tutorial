"""A role and the permissions it gives, read only.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.auth.mixins import PermissionRequiredMixin
from django.contrib.auth.models import Group
from django.urls import reverse
from django.utils.translation import gettext_lazy as _
from django.views.generic import DetailView

from apps.core.mixins import ModalMixin


class RoleDetailView(PermissionRequiredMixin, ModalMixin, DetailView):
    """A role and the permissions it gives, read only.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    permission_required = "auth.view_group"
    model = Group
    context_object_name = "role"
    fragment_template_name = "accounts/role_detail_fragment.html"
    page_template_name = "accounts/role_detail.html"

    def get_context_data(self, **kwargs):
        """Order the permissions by model, so the template can group them."""
        permissions = self.object.permissions.select_related("content_type").order_by(
            "content_type__app_label", "content_type__model", "codename"
        )
        return super().get_context_data(
            permissions=permissions, modal_title=_("Role"), cancel_url=reverse("roles_index"), **kwargs
        )
