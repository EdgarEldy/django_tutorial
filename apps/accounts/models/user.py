"""Django's user, with a unique email and an administrative lock.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models.functions import Lower
from django.utils.translation import gettext_lazy as _


class User(AbstractUser):
    """Django's user, with a unique email and an administrative lock.

    `is_active` plays the part of "enabled". Roles and permissions are
    Django's own groups and permissions.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    email = models.EmailField(_("email address"), unique=True)
    account_locked = models.BooleanField(default=False)

    REQUIRED_FIELDS = ["email"]

    class Meta(AbstractUser.Meta):
        constraints = [
            models.UniqueConstraint(
                Lower("username"),
                name="accounts_user_username_ci",
                violation_error_message=_("A user with that username already exists."),
            ),
            models.UniqueConstraint(
                Lower("email"),
                name="accounts_user_email_ci",
                violation_error_message=_("A user with that email already exists."),
            ),
        ]

    def clean(self):
        """A username with an @ could be mistaken for an email."""
        super().clean()
        if "@" in self.username:
            raise ValidationError({"username": _("A username cannot contain the @ character.")})
