"""Business rules of the accounts: lookup, attempt limit and lock.

The counters live in the cache. With the default local-memory cache each
process counts on its own: use a shared cache when running several.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
import hashlib

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.cache import cache

MAX_ATTEMPTS_PER_SOURCE = 5
ATTEMPT_WINDOW = 15 * 60
FAILURES_BEFORE_LOCK = 10
LOCK_WINDOW = 60 * 60
SOURCES_BEFORE_LOCK = 3
MAX_RESET_REQUESTS = 3


def find_user(identifier):
    """Return the account named by a username or an email, or None."""
    users = get_user_model()._default_manager
    if "@" in identifier:
        matches = list(users.filter(email__iexact=identifier)[:2])
        if len(matches) == 1:
            return matches[0]
    return users.filter(username=identifier).first()


def _key(*parts):
    """Build a cache key that holds no personal data and no forbidden character."""
    return "auth:" + hashlib.sha256("|".join(parts).lower().encode()).hexdigest()


def client_address(request):
    """Address of the client.

    `X-Forwarded-For` is only read behind the proxies declared in
    TRUSTED_PROXY_COUNT, counting from its end: the rest can be forged.
    """
    if request is None:
        return ""
    forwarded = [item.strip() for item in request.META.get("HTTP_X_FORWARDED_FOR", "").split(",") if item.strip()]
    count = settings.TRUSTED_PROXY_COUNT
    if count and len(forwarded) >= count:
        return forwarded[-count]
    return request.META.get("REMOTE_ADDR", "")


def _source_key(request, identifier):
    """Key of the attempts made from one address against one account.

    The username and the email of an account share the same counter.
    """
    user = find_user(identifier)
    target = f"user:{user.pk}" if user else identifier
    return _key("source", client_address(request), target)


def _increment(key, window):
    """Add one to a counter that expires `window` seconds after its creation."""
    cache.add(key, 0, window)
    try:
        return cache.incr(key)
    except ValueError:
        cache.set(key, 1, window)
        return 1


def is_blocked(request, identifier):
    """Tell whether this address has failed too often on this account."""
    return cache.get(_source_key(request, identifier), 0) >= MAX_ATTEMPTS_PER_SOURCE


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


def clear_failures(request, user):
    """Forget the failures of an account that has just signed in."""
    cache.delete_many(
        [
            _key("account", str(user.pk)),
            _key("sources", str(user.pk)),
            _source_key(request, user.get_username()),
        ]
    )


def allow_reset_request(request, email):
    """Count a reset request and tell whether an email may still be sent."""
    by_email = _increment(_key("reset", email), ATTEMPT_WINDOW)
    by_address = _increment(_key("reset-from", client_address(request)), ATTEMPT_WINDOW)
    return by_email <= MAX_RESET_REQUESTS and by_address <= MAX_RESET_REQUESTS * 3
