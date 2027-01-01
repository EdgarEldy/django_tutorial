"""Confirmation, then deletion of a custom role.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib import messages
from django.contrib.auth.mixins import PermissionRequiredMixin
from django.contrib.auth.models import Group
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _
from django.views.generic import DeleteView

from apps.accounts import roles
from apps.core.mixins import ModalDeleteMixin


class RoleDeleteView(PermissionRequiredMixin, ModalDeleteMixin, DeleteView):
    """Confirmation, then deletion of a custom role.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    permission_required = "auth.delete_group"
    model = Group
    success_url = reverse_lazy("roles_index")
    modal_title = _("Delete role")
    success_message = _("The role has been deleted.")

    def form_valid(self, form):
        """The built-in roles stay."""
        if self.object.name in roles.SYSTEM_ROLES:
            messages.error(self.request, _("A built-in role cannot be deleted."))
            return self.done(self.get_success_url())
        return super().form_valid(form)
