"""Return the account named by a username or an email, or None.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.auth import get_user_model


def find_user(identifier):
    """Return the account named by a username or an email, or None."""
    users = get_user_model()._default_manager
    if "@" in identifier:
        matches = list(users.filter(email__iexact=identifier)[:2])
        if len(matches) == 1:
            return matches[0]
    return users.filter(username=identifier).first()
