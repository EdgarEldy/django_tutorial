"""Create an account that waits for its activation.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.auth.decorators import login_not_required
from django.shortcuts import redirect
from django.utils.decorators import method_decorator
from django.views.generic import CreateView

from apps.accounts import services
from apps.accounts.forms import RegistrationForm


@method_decorator(login_not_required, name="dispatch")
class RegisterView(CreateView):
    """Create an account that waits for its activation.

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
        """Save and send the activation link."""
        services.register_account(self.request, form)
        return redirect("register_done")
