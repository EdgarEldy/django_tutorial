"""Rules enforced whoever creates the account.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.core.exceptions import ValidationError
from django.db import IntegrityError

from apps.accounts.models import User
from apps.accounts.tests.auth_test_case import AuthTestCase
from apps.accounts.tests.constants import PASSWORD


class UserConstraintTests(AuthTestCase):
    """Rules enforced whoever creates the account.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def test_01_should_raise_integrity_error_when_email_differs_only_by_case(self):
        """The database refuses it, not only the form."""
        with self.assertRaises(IntegrityError):
            User.objects.create_user("carol", "ALICE@example.com", PASSWORD)

    def test_02_should_raise_integrity_error_when_username_differs_only_by_case(self):
        """Same rule for usernames."""
        with self.assertRaises(IntegrityError):
            User.objects.create_user("Alice", "carol@example.com", PASSWORD)

    def test_03_should_refuse_when_username_holds_an_at_sign(self):
        """Model validation, used by the admin."""
        user = User(username="a@b.com", email="carol@example.com", password="x")

        with self.assertRaises(ValidationError):
            user.full_clean()
