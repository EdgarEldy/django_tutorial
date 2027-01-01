"""Reactions to the sign-in signals of Django.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.auth.signals import user_logged_in, user_login_failed
from django.dispatch import receiver

from apps.accounts import services


@receiver(user_login_failed)
def count_failed_login(sender, credentials, request=None, **kwargs):
    """Record every refused sign-in, wherever it comes from."""
    identifier = credentials.get("username")
    if identifier:
        services.record_failure(request, identifier)


@receiver(user_logged_in)
def reset_failed_logins(sender, request, user, **kwargs):
    """A successful sign-in resets the counters."""
    services.clear_failures(request, user)
