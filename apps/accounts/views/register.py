"""Create an account and sign it in.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_not_required
from django.shortcuts import redirect
from django.utils.decorators import method_decorator
from django.utils.translation import gettext_lazy as _
from django.views.generic import CreateView

from apps.accounts import roles
from apps.accounts.forms import RegistrationForm


@method_decorator(login_not_required, name="dispatch")
class RegisterView(CreateView):
    """Create an account and sign it in.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    form_class = RegistrationForm
    template_name = "accounts/register.html"

    def dispatch(self, request, *args, **kwargs):
        """A signed-in user has nothing to register."""
        if request.user.is_authenticated:
            return redirect("home")
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        """Save, open the session and greet."""
        user = form.save()
        roles.give_default_role(user)
        login(self.request, user)
        messages.success(self.request, _("Your account has been created."))
        return redirect("home")
