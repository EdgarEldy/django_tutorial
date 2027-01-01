"""Account activation by email.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
import re

from django.core import mail
from django.test import override_settings
from django.urls import reverse

from apps.accounts.models import User
from apps.accounts.tests.auth_test_case import AuthTestCase
from apps.accounts.tests.constants import PASSWORD


class ActivationTests(AuthTestCase):
    """The link sent at sign-up.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def register(self):
        """Sign carol up and return the path of the emailed link."""
        data = {
            "first_name": "Carol", "last_name": "Petit", "username": "carol",
            "email": "carol@example.com", "password1": PASSWORD, "password2": PASSWORD,
        }
        with self.captureOnCommitCallbacks(execute=True):
            self.client.post(reverse("register"), data)
        return re.search(r"http://testserver(\S+)", mail.outbox[-1].body).group(1)

    def account(self):
        """Carol as stored."""
        return User.objects.get(username="carol")

    def test_01_should_send_text_and_html_when_account_registers(self):
        """One message with two versions."""
        link = self.register()

        message = mail.outbox[0]
        self.assertEqual(message.to, ["carol@example.com"])
        self.assertIn(link, message.alternatives[0][0])
        self.assertEqual(message.alternatives[0][1], "text/html")

    def test_02_should_activate_when_link_is_opened(self):
        """The account can then sign in."""
        link = self.register()

        self.assertRedirects(self.client.get(link), reverse("login"))

        self.assertTrue(self.account().is_active)
        self.sign_in("carol")
        self.assertTrue(self.is_signed_in())

    def test_03_should_refuse_sign_in_when_account_is_not_activated(self):
        """Inactive until the link is opened."""
        self.register()

        self.sign_in("carol")

        self.assertFalse(self.is_signed_in())

    def test_04_should_refuse_when_link_is_reused(self):
        """A used link is dead."""
        link = self.register()
        self.client.get(link)
        User.objects.filter(username="carol").update(is_active=False)

        response = self.client.get(link)

        self.assertContains(response, "expired or was already used")
        self.assertFalse(self.account().is_active)

    def test_05_should_refuse_when_token_is_forged(self):
        """A changed signature."""
        link = self.register()

        self.client.get(link[:-3] + "xx/")

        self.assertFalse(self.account().is_active)

    def test_06_should_refuse_when_link_has_expired(self):
        """Past the timeout."""
        link = self.register()

        with override_settings(PASSWORD_RESET_TIMEOUT=-1):
            response = self.client.get(link)

        self.assertContains(response, "Send a new link")
        self.assertFalse(self.account().is_active)

    def test_07_should_send_new_link_when_asked_for_pending_account(self):
        """A second email to the same address."""
        link = self.register()

        self.assertRedirects(self.client.post(link), reverse("register_done"))

        self.assertEqual(len(mail.outbox), 2)
        self.assertEqual(mail.outbox[1].to, ["carol@example.com"])

    def test_08_should_refuse_when_account_is_locked(self):
        """A lock wins over the link."""
        link = self.register()
        User.objects.filter(username="carol").update(account_locked=True)

        self.client.get(link)
        self.client.post(link)

        self.assertFalse(self.account().is_active)
        self.assertEqual(len(mail.outbox), 1)
