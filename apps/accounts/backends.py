"""Authentication by username or email.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.auth import get_user_model
from django.contrib.auth.backends import ModelBackend
from django.core.exceptions import PermissionDenied

from apps.accounts.services import find_user, is_blocked


class AccountBackend(ModelBackend):
    """ModelBackend that accepts the email and refuses locked accounts.

    `user_can_authenticate` is also used to load the user of a session, so a
    lock takes effect on sessions that are already open.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def authenticate(self, request, username=None, password=None, **kwargs):
        """Return the user matching the identifier and the password, or None."""
        identifier = username or kwargs.get(get_user_model().USERNAME_FIELD)
        if not identifier or password is None:
            return None
        if request is not None and is_blocked(request, identifier):
            raise PermissionDenied
        user = find_user(identifier)
        if user is None:
            # Hash anyway, so that an unknown account takes as long as a wrong password.
            get_user_model()().set_password(password)
            return None
        if user.check_password(password) and self.user_can_authenticate(user):
            return user
        return None

    def user_can_authenticate(self, user):
        """Add the administrative lock to Django's `is_active` rule."""
        return super().user_can_authenticate(user) and not user.account_locked
