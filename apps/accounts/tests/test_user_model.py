"""Tests of the custom user model.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.auth import get_user_model
from django.db import IntegrityError
from django.test import TestCase

from apps.accounts.models import User


class UserModelTests(TestCase):
    """Rules of `accounts.User`.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """
    def test_01_should_use_custom_user_model_when_project_is_configured(self):
        """AUTH_USER_MODEL points to our model."""
        self.assertIs(get_user_model(), User)

    def test_02_should_not_be_locked_when_user_is_created(self):
        """A new account is usable and its password is hashed."""
        user = User.objects.create_user("alice", "alice@example.com", "s3cret-pass!")

        self.assertFalse(user.account_locked)
        self.assertTrue(user.check_password("s3cret-pass!"))

    def test_03_should_raise_integrity_error_when_email_already_exists(self):
        """The database refuses two accounts with the same email."""
        User.objects.create_user("alice", "same@example.com", "s3cret-pass!")

        with self.assertRaises(IntegrityError):
            User.objects.create_user("bob", "same@example.com", "s3cret-pass!")
