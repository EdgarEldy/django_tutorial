"""Own name and email.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django import forms
from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _


class ProfileForm(forms.ModelForm):
    """Own name and email.

    The email identifies the account and receives the password reset links, so
    changing it asks for the password.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    current_password = forms.CharField(
        required=False,
        label=_("Current password"),
        help_text=_("Needed to change the email address."),
        widget=forms.PasswordInput(attrs={"autocomplete": "current-password"}),
    )

    class Meta:
        model = get_user_model()
        fields = ["first_name", "last_name", "email"]

    def __init__(self, *args, **kwargs):
        """Remember the stored email."""
        super().__init__(*args, **kwargs)
        self.previous_email = self.instance.email

    def clean_email(self):
        """Lower case, and unused by another account."""
        email = self.cleaned_data["email"].lower()
        others = get_user_model()._default_manager.exclude(pk=self.instance.pk)
        if others.filter(email__iexact=email).exists():
            raise forms.ValidationError(_("A user with that email already exists."))
        return email

    def clean(self):
        """Check the password when the email changes."""
        cleaned = super().clean()
        email = cleaned.get("email")
        if email and email != self.previous_email.lower():
            if not self.instance.check_password(cleaned.get("current_password", "")):
                self.add_error("current_password", _("Your password is incorrect."))
        return cleaned
