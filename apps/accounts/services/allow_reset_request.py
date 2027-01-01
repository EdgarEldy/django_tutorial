"""Count a reset request and tell whether an email may still be sent.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from apps.accounts.services.client_address import client_address
from apps.accounts.services.constants import ATTEMPT_WINDOW
from apps.accounts.services.increment import _increment
from apps.accounts.services.key import _key


MAX_RESET_REQUESTS = 3


def allow_reset_request(request, email):
    """Count a reset request and tell whether an email may still be sent."""
    by_email = _increment(_key("reset", email), ATTEMPT_WINDOW)
    by_address = _increment(_key("reset-from", client_address(request)), ATTEMPT_WINDOW)
    return by_email <= MAX_RESET_REQUESTS and by_address <= MAX_RESET_REQUESTS * 3
