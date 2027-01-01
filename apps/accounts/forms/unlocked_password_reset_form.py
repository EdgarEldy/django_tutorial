"""Send no reset link to a locked account, without saying so.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.auth.forms import PasswordResetForm


class UnlockedPasswordResetForm(PasswordResetForm):
    """Send no reset link to a locked account, without saying so.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def get_users(self, email):
        """Leave locked accounts out of Django's selection."""
        return (user for user in super().get_users(email) if not user.account_locked)
