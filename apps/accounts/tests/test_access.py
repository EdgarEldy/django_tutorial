"""What an anonymous visitor may see, and basic protections.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.test import Client
from django.urls import reverse

from apps.accounts.tests.auth_test_case import AuthTestCase
from apps.accounts.tests.constants import PASSWORD


class AccessTests(AuthTestCase):
    """What an anonymous visitor may see, and basic protections.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def test_01_should_redirect_to_login_when_anonymous(self):
        """Pages are protected by default."""
        self.assertRedirects(self.client.get("/"), reverse("login") + "?next=/")

    def test_02_should_answer_when_page_is_public(self):
        """The authentication pages and the health check are open."""
        for name in ["login", "register", "password_reset", "health"]:
            with self.subTest(name=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)

    def test_03_should_show_user_menu_when_signed_in(self):
        """The toolbar names the account, escaped."""
        self.user.first_name = "<script>"
        self.user.save()
        self.client.force_login(self.user)

        response = self.client.get("/")

        self.assertContains(response, "&lt;script&gt;")
        self.assertContains(response, "Sign out")

    def test_04_should_refuse_when_csrf_token_is_missing(self):
        """Forms are protected against cross-site requests."""
        client = Client(enforce_csrf_checks=True)

        response = client.post(reverse("login"), {"username": "alice", "password": PASSWORD})

        self.assertEqual(response.status_code, 403)

    def test_05_should_forbid_framing_when_page_is_served(self):
        """Clickjacking protection."""
        self.assertEqual(self.client.get(reverse("login"))["X-Frame-Options"], "DENY")

    def test_06_should_refuse_when_host_is_unknown(self):
        """Host header validation."""
        response = self.client.get(reverse("login"), HTTP_HOST="evil.example.org")

        self.assertEqual(response.status_code, 400)

    def test_07_should_refuse_when_identifier_carries_sql(self):
        """The ORM passes the identifier as a value."""
        self.sign_in("alice' OR '1'='1", "x")

        self.assertFalse(self.is_signed_in())
