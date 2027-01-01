"""Identity, roles and lock of an account.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.auth.mixins import PermissionRequiredMixin
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _
from django.views.generic import UpdateView

from apps.accounts.forms import UserForm
from apps.accounts.selectors import manageable_accounts
from apps.core.mixins import ModalFormMixin


class UserUpdateView(PermissionRequiredMixin, ModalFormMixin, UpdateView):
    """Identity, roles and lock of an account.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    permission_required = "accounts.change_user"
    form_class = UserForm
    # Not "user": that name belongs to the signed-in account in templates.
    context_object_name = "account"
    success_url = reverse_lazy("users_index")
    modal_title = _("Edit user")
    submit_label = _("Save changes")
    success_message = _("The user has been updated.")

    def get_queryset(self):
        """Only the accounts the editor may manage."""
        return manageable_accounts(self.request.user)

    def get_form_kwargs(self):
        """The form depends on who edits."""
        return {**super().get_form_kwargs(), "editor": self.request.user}
