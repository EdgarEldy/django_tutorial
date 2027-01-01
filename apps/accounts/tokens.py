"""Signed token of the account activation link.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.auth.tokens import PasswordResetTokenGenerator


class ActivationTokenGenerator(PasswordResetTokenGenerator):
    """Signed with `SECRET_KEY`, so no table; dead as soon as the account is active.

    It expires after `PASSWORD_RESET_TIMEOUT`.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    key_salt = "apps.accounts.tokens.ActivationTokenGenerator"

    def _make_hash_value(self, user, timestamp):
        """Add `is_active` to what Django hashes."""
        return f"{super()._make_hash_value(user, timestamp)}{user.is_active}"


activation_token = ActivationTokenGenerator()
