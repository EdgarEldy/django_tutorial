"""Lock an account from the user list.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib import messages
from django.contrib.auth.mixins import PermissionRequiredMixin
from django.shortcuts import get_object_or_404, redirect
from django.utils.translation import gettext_lazy as _
from django.views import View

from apps.accounts import services
from apps.accounts.selectors import manageable_accounts


class UserLockView(PermissionRequiredMixin, View):
    """Lock an account from the user list, by POST only.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    permission_required = "accounts.change_user"
    locked = True
    success_message = _("The account has been locked.")

    def post(self, request, pk):
        """Never one's own account."""
        account = get_object_or_404(manageable_accounts(request.user), pk=pk)
        if account.pk == request.user.pk:
            messages.error(request, _("You cannot lock your own account."))
        else:
            services.set_account_lock(account, self.locked)
            messages.success(request, self.success_message)
        return redirect("users_index")
