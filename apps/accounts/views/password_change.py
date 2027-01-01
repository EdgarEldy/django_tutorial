"""Change of one's own password.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib import messages
from django.contrib.auth import views as auth_views
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _


class PasswordChangeView(auth_views.PasswordChangeView):
    """Change of one's own password; the current session stays open.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    template_name = "partials/form_page.html"
    success_url = reverse_lazy("profile")
    extra_context = {
        "modal_title": _("Change password"),
        "submit_label": _("Change password"),
        "cancel_url": reverse_lazy("profile"),
    }

    def form_valid(self, form):
        """Confirm on the profile page."""
        response = super().form_valid(form)
        messages.success(self.request, _("Your password has been changed."))
        return response
