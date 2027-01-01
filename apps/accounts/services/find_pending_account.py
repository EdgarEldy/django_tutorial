"""Account still waiting for its activation.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.auth import get_user_model
from django.utils.http import urlsafe_base64_decode


def find_pending_account(uidb64):
    """The never used, inactive and unlocked account named by the link, or None."""
    try:
        pk = int(urlsafe_base64_decode(uidb64).decode())
    except (ValueError, OverflowError):
        return None
    pending = get_user_model()._default_manager.filter(
        pk=pk, is_active=False, last_login=None, account_locked=False
    )
    return pending.first()
