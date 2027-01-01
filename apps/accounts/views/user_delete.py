"""Confirmation, then deletion of an account.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib import messages
from django.contrib.auth.mixins import PermissionRequiredMixin
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _
from django.views.generic import DeleteView

from apps.accounts.selectors import manageable_accounts
from apps.core.mixins import ModalDeleteMixin


class UserDeleteView(PermissionRequiredMixin, ModalDeleteMixin, DeleteView):
    """Confirmation, then deletion of an account.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    permission_required = "accounts.delete_user"
    context_object_name = "account"
    success_url = reverse_lazy("users_index")
    modal_title = _("Delete user")
    success_message = _("The user has been deleted.")
    protected_message = _("This user has recorded activity and cannot be deleted. Lock the account instead.")

    def get_queryset(self):
        """Only the accounts the editor may manage."""
        return manageable_accounts(self.request.user)

    def form_valid(self, form):
        """Never one's own account."""
        if self.object.pk == self.request.user.pk:
            messages.error(self.request, _("You cannot delete your own account."))
            return self.done(self.get_success_url())
        return super().form_valid(form)
