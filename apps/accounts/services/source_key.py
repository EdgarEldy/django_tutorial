"""Key of the attempts made from one address against one account.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from apps.accounts.services.client_address import client_address
from apps.accounts.services.find_user import find_user
from apps.accounts.services.key import _key


def _source_key(request, identifier):
    """Key of the attempts made from one address against one account.

    The username and the email of an account share the same counter.
    """
    user = find_user(identifier)
    target = f"user:{user.pk}" if user else identifier
    return _key("source", client_address(request), target)
