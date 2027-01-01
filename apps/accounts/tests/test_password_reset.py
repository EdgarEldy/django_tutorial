"""Tests of the forgotten password.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
import re
from datetime import datetime, timedelta
from unittest.mock import patch

from django.conf import settings
from django.contrib.auth.tokens import default_token_generator
from django.core import mail
from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse

from apps.accounts import services
from apps.accounts.models import User

PASSWORD = "Str0ng-pass-word!"
NEW_PASSWORD = "An0ther-pass-word!"


class PasswordResetTests(TestCase):
    """From the request to the new password.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def setUp(self):
        """Create the account that forgot its password."""
        cache.clear()
        self.user = User.objects.create_user("alice", "alice@example.com", PASSWORD)

    def request_link(self, email="alice@example.com"):
        """Post the forgotten password form."""
        return self.client.post(reverse("password_reset"), {"email": email})

    def emailed_path(self):
        """Path of the link found in the message."""
        return re.search(r"http://testserver(\S+)", mail.outbox[0].body).group(1)

    def choose_password(self, path):
        """Follow the link and post the new password."""
        page = self.client.get(path, follow=True)
        target = page.redirect_chain[-1][0] if page.redirect_chain else path
        return self.client.post(target, {"new_password1": NEW_PASSWORD, "new_password2": NEW_PASSWORD})

    def test_01_should_send_link_when_email_is_known(self):
        """One message with a text and an HTML part."""
        self.assertRedirects(self.request_link(), reverse("password_reset_done"))

        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].alternatives[0][1], "text/html")

    def test_02_should_answer_the_same_when_email_is_unknown(self):
        """The page does not reveal which emails exist."""
        self.assertRedirects(self.request_link("nobody@example.com"), reverse("password_reset_done"))
        self.assertEqual(len(mail.outbox), 0)

    def test_03_should_send_nothing_when_account_is_locked(self):
        """A lock cannot be bypassed by a reset."""
        User.objects.filter(pk=self.user.pk).update(account_locked=True)

        self.assertRedirects(self.request_link(), reverse("password_reset_done"))
        self.assertEqual(len(mail.outbox), 0)

    def test_04_should_change_password_when_link_is_followed(self):
        """The new password replaces the old one."""
        self.request_link()

        response = self.choose_password(self.emailed_path())

        self.assertRedirects(response, reverse("password_reset_complete"))
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(NEW_PASSWORD))

    def test_05_should_refuse_when_link_is_reused(self):
        """A link works once."""
        self.request_link()
        path = self.emailed_path()
        self.choose_password(path)

        self.assertContains(self.client.get(path, follow=True), "invalid or has expired")

    def test_06_should_refuse_when_link_is_forged(self):
        """An altered token is rejected."""
        self.request_link()
        path = self.emailed_path().rstrip("/") + "x/"

        self.assertContains(self.client.get(path, follow=True), "invalid or has expired")

    def test_07_should_refuse_when_link_has_expired(self):
        """The link lives for PASSWORD_RESET_TIMEOUT seconds."""
        self.request_link()
        later = datetime.now() + timedelta(seconds=settings.PASSWORD_RESET_TIMEOUT + 60)

        with patch.object(default_token_generator, "_now", return_value=later):
            response = self.client.get(self.emailed_path(), follow=True)

        self.assertContains(response, "invalid or has expired")

    def test_08_should_refuse_when_account_is_locked_after_the_request(self):
        """A pending link stops working with the lock."""
        self.request_link()
        User.objects.filter(pk=self.user.pk).update(account_locked=True)

        response = self.client.get(self.emailed_path(), follow=True)

        self.assertContains(response, "invalid or has expired")

    def test_09_should_stop_sending_when_requests_are_repeated(self):
        """A mailbox cannot be flooded, and the answer stays the same."""
        for _ in range(services.MAX_RESET_REQUESTS + 2):
            response = self.request_link()

        self.assertRedirects(response, reverse("password_reset_done"))
        self.assertEqual(len(mail.outbox), services.MAX_RESET_REQUESTS)

    def test_10_should_keep_token_out_of_logs_when_link_is_opened(self):
        """The request log shows the route, never the token."""
        self.request_link()
        path = self.emailed_path()
        token = path.rstrip("/").split("/")[-1]

        with self.assertLogs("core.requests", level="INFO") as logs:
            self.client.get(path)

        self.assertNotIn(token, " ".join(logs.output))
        self.assertIn("<token>", " ".join(logs.output))
