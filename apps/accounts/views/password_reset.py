"""Ask for the email of the account whose password was forgotten.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.auth import views as auth_views
from django.http import HttpResponseRedirect

from apps.accounts import services
from apps.accounts.forms import UnlockedPasswordResetForm


class PasswordResetView(auth_views.PasswordResetView):
    """Ask for the email of the account whose password was forgotten.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    form_class = UnlockedPasswordResetForm
    template_name = "accounts/password_reset_form.html"
    email_template_name = "accounts/password_reset_email.txt"
    html_email_template_name = "accounts/password_reset_email.html"
    subject_template_name = "accounts/password_reset_subject.txt"

    def form_valid(self, form):
        """Past the limit, answer the same page but send nothing."""
        if not services.allow_reset_request(self.request, form.cleaned_data["email"]):
            return HttpResponseRedirect(self.get_success_url())
        return super().form_valid(form)
