"""Pages of the authentication: sign up, sign in and password reset.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from apps.accounts.views.register import RegisterView
from apps.accounts.views.login import LoginView
from apps.accounts.views.password_reset import PasswordResetView
from apps.accounts.views.password_reset_confirm import PasswordResetConfirmView

__all__ = [
    "RegisterView",
    "LoginView",
    "PasswordResetView",
    "PasswordResetConfirmView",
]
