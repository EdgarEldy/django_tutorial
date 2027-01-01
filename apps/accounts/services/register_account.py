"""Create an account that waits for its activation.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.db import transaction

from apps.accounts import roles
from apps.accounts.services.send_activation_email import send_activation_email


def register_account(request, form):
    """Save the account inactive, give it its role and email it once committed."""
    with transaction.atomic():
        user = form.save(commit=False)
        user.is_active = False
        user.save()
        roles.give_default_role(user)
        transaction.on_commit(lambda: send_activation_email(request, user), robust=True)
    return user
