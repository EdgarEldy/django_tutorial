"""Business rules of the accounts: lookup, attempt limit and lock.

The counters live in the cache. With the default local-memory cache each
process counts on its own: use a shared cache when running several.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from apps.accounts.services.is_blocked import MAX_ATTEMPTS_PER_SOURCE, is_blocked
from apps.accounts.services.constants import ATTEMPT_WINDOW
from apps.accounts.services.record_failure import (
    FAILURES_BEFORE_LOCK,
    LOCK_WINDOW,
    SOURCES_BEFORE_LOCK,
    record_failure,
)
from apps.accounts.services.allow_reset_request import MAX_RESET_REQUESTS, allow_reset_request
from apps.accounts.services.find_user import find_user
from apps.accounts.services.client_address import client_address
from apps.accounts.services.clear_failures import clear_failures
from apps.accounts.services.send_activation_email import send_activation_email
from apps.accounts.services.register_account import register_account
from apps.accounts.services.find_pending_account import find_pending_account
from apps.accounts.services.activate_account import activate_account
from apps.accounts.services.set_account_lock import set_account_lock

__all__ = [
    "MAX_ATTEMPTS_PER_SOURCE",
    "ATTEMPT_WINDOW",
    "FAILURES_BEFORE_LOCK",
    "LOCK_WINDOW",
    "SOURCES_BEFORE_LOCK",
    "MAX_RESET_REQUESTS",
    "find_user",
    "client_address",
    "is_blocked",
    "record_failure",
    "clear_failures",
    "allow_reset_request",
    "send_activation_email",
    "register_account",
    "find_pending_account",
    "activate_account",
    "set_account_lock",
]
