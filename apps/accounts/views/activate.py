"""Activate an account from its emailed link, or send a new link.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib import messages
from django.contrib.auth.decorators import login_not_required
from django.shortcuts import redirect, render
from django.utils.decorators import method_decorator
from django.utils.translation import gettext_lazy as _
from django.views.generic import View

from apps.accounts import services


@method_decorator(login_not_required, name="dispatch")
class ActivateView(View):
    """Activate an account from its emailed link, or send a new link.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def get(self, request, uidb64, token):
        """Activate, or explain that the link no longer works."""
        if services.activate_account(uidb64, token):
            messages.success(request, _("Your account is active. You can sign in."))
            return redirect("login")
        pending = services.find_pending_account(uidb64) is not None
        return render(request, "accounts/activation_invalid.html", {"pending": pending})

    def post(self, request, uidb64, token):
        """A new link, to the address of the account and within the email limit."""
        user = services.find_pending_account(uidb64)
        if user is not None and services.allow_reset_request(request, user.email):
            services.send_activation_email(request, user)
        return redirect("register_done")
