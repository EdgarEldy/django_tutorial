"""Lock or unlock an account.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""


def set_account_lock(account, locked):
    """A locked account cannot sign in, and its open sessions stop working."""
    account.account_locked = locked
    account.save(update_fields=["account_locked"])
