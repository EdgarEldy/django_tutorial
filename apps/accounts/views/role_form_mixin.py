"""Shared by creation and change.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.auth.mixins import PermissionRequiredMixin
from django.contrib.auth.models import Group
from django.urls import reverse_lazy

from apps.accounts.forms import RoleForm
from apps.core.mixins import ModalFormMixin


class RoleFormMixin(PermissionRequiredMixin, ModalFormMixin):
    """Shared by creation and change.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    model = Group
    form_class = RoleForm
    success_url = reverse_lazy("roles_index")

    def get_form_kwargs(self):
        """The form limits the choices to the editor's permissions."""
        return {**super().get_form_kwargs(), "editor": self.request.user}
