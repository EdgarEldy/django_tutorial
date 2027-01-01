"""Forms of the authentication screens.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm, PasswordResetForm, UserCreationForm
from django.utils.translation import gettext_lazy as _

from apps.accounts import services


class RegistrationForm(UserCreationForm):
    """Sign-up: username, email and a password checked by the validators.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    class Meta:
        model = get_user_model()
        fields = ["username", "email"]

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


class LoginForm(AuthenticationForm):
    """Sign-in by username or email, with "remember me" and an attempt limit.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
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


class UnlockedPasswordResetForm(PasswordResetForm):
    """Send no reset link to a locked account, without saying so.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def get_users(self, email):
        """Leave locked accounts out of Django's selection."""
        return (user for user in super().get_users(email) if not user.account_locked)
