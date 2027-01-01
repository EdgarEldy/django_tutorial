"""Record every refused sign-in, wherever it comes from.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.auth.signals import user_login_failed
from django.dispatch import receiver

from apps.accounts import services


@receiver(user_login_failed)
def count_failed_login(sender, credentials, request=None, **kwargs):
    """Record every refused sign-in, wherever it comes from."""
    identifier = credentials.get("username")
    if identifier:
        services.record_failure(request, identifier)
