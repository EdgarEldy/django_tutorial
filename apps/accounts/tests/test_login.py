"""Sign-in and sign-out.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.urls import reverse

from apps.accounts.models import User
from apps.accounts.tests.auth_test_case import AuthTestCase
from apps.accounts.tests.constants import PASSWORD


class LoginTests(AuthTestCase):
    """Sign-in and sign-out.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def test_01_should_sign_in_when_username_is_used(self):
        """The usual identifier."""
        self.assertRedirects(self.sign_in(), reverse("home"))

    def test_02_should_sign_in_when_email_is_used(self):
        """The email works, whatever its case."""
        self.assertRedirects(self.sign_in("ALICE@example.com"), reverse("home"))

    def test_03_should_refuse_when_password_is_wrong(self):
        """The page is shown again."""
        self.assertContains(self.sign_in(password="wrong"), "inline-error")
        self.assertFalse(self.is_signed_in())

    def test_04_should_refuse_when_account_is_locked(self):
        """A locked account cannot sign in."""
        User.objects.filter(pk=self.user.pk).update(account_locked=True)

        self.sign_in()

        self.assertFalse(self.is_signed_in())

    def test_05_should_refuse_when_account_is_inactive(self):
        """Nor can a disabled one."""
        User.objects.filter(pk=self.user.pk).update(is_active=False)

        self.sign_in()

        self.assertFalse(self.is_signed_in())

    def test_06_should_end_open_session_when_account_gets_locked(self):
        """The lock applies to the next request."""
        self.sign_in()
        User.objects.filter(pk=self.user.pk).update(account_locked=True)

        response = self.client.get(reverse("home"))

        self.assertRedirects(response, reverse("login") + "?next=/", fetch_redirect_response=False)

    def test_07_should_end_with_browser_when_remember_me_is_off(self):
        """The session cookie has no lifetime."""
        self.sign_in()

        self.assertTrue(self.client.session.get_expire_at_browser_close())

    def test_08_should_keep_session_when_remember_me_is_on(self):
        """The session outlives the browser."""
        self.sign_in(remember_me="on")

        self.assertFalse(self.client.session.get_expire_at_browser_close())

    def test_09_should_ignore_next_when_it_points_elsewhere(self):
        """No open redirect."""
        response = self.client.post(
            reverse("login") + "?next=https://evil.example.org/",
            {"username": "alice", "password": PASSWORD},
        )

        self.assertRedirects(response, reverse("home"))

    def test_10_should_sign_out_when_logout_is_posted(self):
        """Sign-out is a POST."""
        self.sign_in()

        self.assertRedirects(self.client.post(reverse("logout")), reverse("login"))
        self.assertFalse(self.is_signed_in())

    def test_11_should_refuse_when_logout_is_a_get(self):
        """A link cannot sign the user out."""
        self.sign_in()

        self.assertEqual(self.client.get(reverse("logout")).status_code, 405)
