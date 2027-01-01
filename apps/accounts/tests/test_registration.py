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
        data = {
            "first_name": "Bob", "last_name": "Martin", "username": "bob",
            "email": "Bob@Example.com", "password1": PASSWORD, "password2": PASSWORD,
        }
        return self.client.post(reverse("register"), {**data, **changes})

    def test_01_should_create_inactive_account_when_data_is_valid(self):
        """The account exists, in lower case, and waits for its activation."""
        self.assertRedirects(self.register(), reverse("register_done"))

        user = User.objects.get(username="bob")
        self.assertEqual((user.email, user.is_active), ("bob@example.com", False))
        self.assertFalse(self.is_signed_in())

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

    def test_05_should_refuse_when_a_name_is_missing(self):
        """The first and last names are required."""
        response = self.register(first_name="", last_name="")

        self.assertEqual(set(response.context["form"].errors), {"first_name", "last_name"})
        self.assertFalse(User.objects.filter(username="bob").exists())

    def test_06_should_show_full_name_and_initials_when_registered(self):
        """The user menu names the new account."""
        self.register()
        User.objects.filter(username="bob").update(is_active=True)
        self.client.force_login(User.objects.get(username="bob"))
        response = self.client.get(reverse("home"))

        self.assertContains(response, "Bob Martin")
        self.assertContains(response, '<span class="avatar">BM</span>')

    def test_07_should_load_password_toggle_when_form_is_shown(self):
        """The authentication pages load the script showing passwords."""
        self.assertContains(self.client.get(reverse("register")), "js/shopadmin.js")

    def test_08_should_mark_name_fields_when_form_is_shown(self):
        """The style sheet places the two names side by side."""
        response = self.client.get(reverse("register"))

        self.assertContains(response, 'class="register-form"')
        self.assertContains(response, "field-first_name")
        self.assertContains(response, "field-last_name")

    def test_09_should_not_offer_at_sign_when_form_is_shown(self):
        """The help text matches what the username accepts."""
        response = self.client.get(reverse("register"))

        self.assertContains(response, "Letters, digits and ./+/-/_ only.")
        self.assertNotContains(response, "@/./+/-/_")

    def test_10_should_translate_form_when_language_is_french(self):
        """Neither the email label nor the username help stays in English."""
        response = self.client.get(reverse("register"), HTTP_ACCEPT_LANGUAGE="fr")

        self.assertContains(response, "Uniquement des lettres")
        self.assertNotContains(response, "Email address")
