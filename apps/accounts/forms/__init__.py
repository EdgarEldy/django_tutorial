"""Forms of the authentication screens.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from apps.accounts.forms.registration_form import RegistrationForm
from apps.accounts.forms.login_form import LoginForm
from apps.accounts.forms.unlocked_password_reset_form import UnlockedPasswordResetForm

__all__ = [
    "RegistrationForm",
    "LoginForm",
    "UnlockedPasswordResetForm",
]
