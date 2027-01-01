"""Sign-in by username or email, with "remember me" and an attempt limit.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.utils.translation import gettext_lazy as _

from apps.accounts import services


class LoginForm(AuthenticationForm):
    """Sign-in by username or email, with "remember me" and an attempt limit.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    remember_me = forms.BooleanField(required=False, label=_("Remember me"))

    def __init__(self, *args, **kwargs):
        """Label the identifier field for both of its uses."""
        super().__init__(*args, **kwargs)
        self.fields["username"].label = _("Username or email")
        self.fields["username"].max_length = 254
        self.fields["username"].widget.attrs["maxlength"] = 254

    def clean(self):
        """Stop before checking the password when the source is blocked."""
        identifier = self.cleaned_data.get("username")
        if identifier and services.is_blocked(self.request, identifier):
            raise forms.ValidationError(
                _("Too many attempts. Try again in a few minutes."), code="too_many_attempts"
            )
        return super().clean()
