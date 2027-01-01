"""Sign-up.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.urls import reverse

from apps.accounts.models import User
from apps.accounts.tests.auth_test_case import AuthTestCase
from apps.accounts.tests.constants import PASSWORD


class RegistrationTests(AuthTestCase):
    """Sign-up.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def register(self, **changes):
        """Post the registration form with one account."""
        data = {"username": "bob", "email": "Bob@Example.com", "password1": PASSWORD, "password2": PASSWORD}
        return self.client.post(reverse("register"), {**data, **changes})

    def test_01_should_create_and_sign_in_when_data_is_valid(self):
        """The account exists, in lower case, and is signed in."""
        self.assertRedirects(self.register(), reverse("home"))

        self.assertEqual(User.objects.get(username="bob").email, "bob@example.com")
        self.assertTrue(self.is_signed_in())

    def test_02_should_refuse_when_password_is_too_simple(self):
        """The validators run on sign-up."""
        response = self.register(password1="onlyletterspassword", password2="onlyletterspassword")

        self.assertContains(response, "one digit and one symbol")
        self.assertFalse(User.objects.filter(username="bob").exists())

    def test_03_should_refuse_when_email_exists_in_another_case(self):
        """Emails are unique whatever their case."""
        self.assertContains(self.register(email="ALICE@example.com"), "already exists")

    def test_04_should_refuse_when_username_holds_an_at_sign(self):
        """A username cannot impersonate an email."""
        self.assertContains(self.register(username="alice@example.com"), "cannot contain")
