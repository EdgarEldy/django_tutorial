"""Own profile and password.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.test import TestCase
from django.urls import reverse

from apps.accounts.tests.factories import make_user

PASSWORD = "Str0ng-pass-word!"


class ProfileTests(TestCase):
    """Own profile and password.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def setUp(self):
        """A signed-in user with a password."""
        self.account = make_user()
        self.account.set_password(PASSWORD)
        self.account.save()
        self.client.force_login(self.account)

    def save(self, **changes):
        """Post the profile form."""
        data = {"first_name": "Bob", "last_name": "Kay", "email": self.account.email, **changes}
        response = self.client.post(reverse("profile_edit"), data)
        self.account.refresh_from_db()
        return response

    def test_01_should_update_name_when_email_is_unchanged(self):
        """No password needed."""
        self.assertRedirects(self.save(), reverse("profile"))

        self.assertEqual(self.account.get_full_name(), "Bob Kay")

    def test_02_should_refuse_new_email_when_password_is_wrong(self):
        """The stored address stays, also in the page header."""
        response = self.save(email="new@test.local", current_password="nope")

        self.assertContains(response, "password is incorrect")
        self.assertEqual(response.context["user"].email, "bob@test.local")
        self.assertEqual(self.account.email, "bob@test.local")

    def test_03_should_change_email_when_password_is_right(self):
        """In lower case."""
        self.save(email="New@Test.local", current_password=PASSWORD)

        self.assertEqual(self.account.email, "new@test.local")

    def test_04_should_change_password_and_stay_signed_in_when_data_is_valid(self):
        """The session survives."""
        new = "An0ther-pass-word!"
        data = {"old_password": PASSWORD, "new_password1": new, "new_password2": new}

        self.assertRedirects(self.client.post(reverse("password_change"), data), reverse("profile"))

        self.account.refresh_from_db()
        self.assertTrue(self.account.check_password(new))
        self.assertEqual(self.client.get(reverse("profile")).status_code, 200)

    def test_05_should_show_account_when_profile_is_opened(self):
        """Identity, state, permissions and the way to the form."""
        response = self.client.get(reverse("profile"))

        self.assertContains(response, "bob@test.local")
        self.assertContains(response, "<code>catalog.view_product</code>")
        self.assertContains(response, f'href="{reverse("profile_edit")}" data-modal')
