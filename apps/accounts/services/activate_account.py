"""Activate the account named by a valid link.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.utils import timezone

from apps.accounts.services.find_pending_account import find_pending_account
from apps.accounts.tokens import activation_token


def activate_account(uidb64, token):
    """Activate and return True; False for a forged, expired or used link."""
    user = find_pending_account(uidb64)
    if user is None or not activation_token.check_token(user, token):
        return False
    user.is_active = True
    # Dated as a first sign-in: the link and "send a new link" stay dead even if
    # the account is deactivated again.
    user.last_login = timezone.now()
    user.save(update_fields=["is_active", "last_login"])
    return True
