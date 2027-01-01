"""Sign-up: names, username, email and a password checked by the validators.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from django.utils.translation import gettext_lazy as _


class RegistrationForm(UserCreationForm):
    """Sign-up: names, username, email and a password checked by the validators.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    class Meta:
        model = get_user_model()
        fields = ["first_name", "last_name", "username", "email"]

    def __init__(self, *args, **kwargs):
        """Ask for both names, and do not offer the @ the username refuses."""
        super().__init__(*args, **kwargs)
        for name in ("first_name", "last_name"):
            self.fields[name].required = True
        self.fields["username"].help_text = _("Required. 150 characters or fewer. Letters, digits and ./+/-/_ only.")

    def clean_username(self):
        """Keep usernames distinct from emails, which also identify an account."""
        username = self.cleaned_data["username"]
        if "@" in username:
            raise forms.ValidationError(_("A username cannot contain the @ character."))
        if get_user_model()._default_manager.filter(username__iexact=username).exists():
            raise forms.ValidationError(_("A user with that username already exists."))
        return username

    def clean_email(self):
        """Refuse an email already used, whatever its case."""
        email = self.cleaned_data["email"].lower()
        if get_user_model()._default_manager.filter(email__iexact=email).exists():
            raise forms.ValidationError(_("A user with that email already exists."))
        return email
