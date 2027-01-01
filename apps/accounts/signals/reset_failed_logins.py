"""A successful sign-in resets the counters.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.auth.signals import user_logged_in
from django.dispatch import receiver

from apps.accounts import services


@receiver(user_logged_in)
def reset_failed_logins(sender, request, user, **kwargs):
    """A successful sign-in resets the counters."""
    services.clear_failures(request, user)
