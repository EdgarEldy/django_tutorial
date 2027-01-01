"""Count a failed sign-in and lock the account when several addresses insist.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.core.cache import cache
from django.core.mail import mail_admins

from apps.accounts.services.client_address import client_address
from apps.accounts.services.constants import ATTEMPT_WINDOW
from apps.accounts.services.find_user import find_user
from apps.accounts.services.increment import _increment
from apps.accounts.services.is_blocked import is_blocked
from apps.accounts.services.key import _key
from apps.accounts.services.source_key import _source_key


FAILURES_BEFORE_LOCK = 10
LOCK_WINDOW = 60 * 60
SOURCES_BEFORE_LOCK = 3


def record_failure(request, identifier):
    """Count a failed sign-in and lock the account when several addresses insist.

    A single address is blocked but can never lock the account of someone else.
    """
    if is_blocked(request, identifier):
        return
    _increment(_source_key(request, identifier), ATTEMPT_WINDOW)
    user = find_user(identifier)
    if user is None or user.account_locked:
        return
    counter, seen = _key("account", str(user.pk)), _key("sources", str(user.pk))
    failures = _increment(counter, LOCK_WINDOW)
    sources = cache.get(seen, set()) | {client_address(request)}
    cache.set(seen, sources, LOCK_WINDOW)
    if failures >= FAILURES_BEFORE_LOCK and len(sources) >= SOURCES_BEFORE_LOCK:
        user.account_locked = True
        user.save(update_fields=["account_locked"])
        # Start from zero once an administrator unlocks the account.
        cache.delete_many([counter, seen])
        mail_admins(
            "Account locked",
            f"The account {user.get_username()} was locked after repeated failed sign-ins.",
            fail_silently=True,
        )
