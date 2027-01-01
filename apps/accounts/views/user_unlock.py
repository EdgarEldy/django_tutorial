"""Unlock an account from the user list.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.utils.translation import gettext_lazy as _

from apps.accounts.views.user_lock import UserLockView


class UserUnlockView(UserLockView):
    """Unlock an account from the user list.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    locked = False
    success_message = _("The account has been unlocked.")
