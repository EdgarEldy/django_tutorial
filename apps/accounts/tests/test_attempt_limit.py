"""Repeated failures.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.test import override_settings
from django.urls import reverse

from apps.accounts import services
from apps.accounts.models import User
from apps.accounts.tests.auth_test_case import AuthTestCase
from apps.accounts.tests.constants import PASSWORD


class AttemptLimitTests(AuthTestCase):
    """Repeated failures.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def test_01_should_block_source_when_attempts_are_exhausted(self):
        """Even the right password is refused for a while."""
        for _ in range(services.MAX_ATTEMPTS_PER_SOURCE):
            self.sign_in(password="wrong")

        self.assertContains(self.sign_in(), "Too many attempts")
        self.assertFalse(self.is_signed_in())

    def test_02_should_lock_account_when_failures_pile_up(self):
        """Failures from several sources lock the account."""
        for attempt in range(services.FAILURES_BEFORE_LOCK):
            self.client.defaults["REMOTE_ADDR"] = f"10.0.0.{attempt % 3}"
            self.sign_in(password="wrong")

        self.user.refresh_from_db()
        self.assertTrue(self.user.account_locked)

    def test_03_should_reset_counters_when_sign_in_succeeds(self):
        """Old mistakes are forgotten."""
        for _ in range(services.MAX_ATTEMPTS_PER_SOURCE - 1):
            self.sign_in(password="wrong")
        self.sign_in()
        self.client.post(reverse("logout"))
        self.sign_in(password="wrong")

        self.sign_in()

        self.assertTrue(self.is_signed_in())


    def test_04_should_not_lock_account_when_one_source_uses_both_identifiers(self):
        """Username and email share one counter, and one address cannot lock."""
        for identifier in ["alice", "alice@example.com"] * services.FAILURES_BEFORE_LOCK:
            self.sign_in(identifier, "wrong")

        self.user.refresh_from_db()
        self.assertFalse(self.user.account_locked)

    def test_05_should_stay_unlocked_when_one_failure_follows_an_unlock(self):
        """The counter restarts after a lock."""
        for attempt in range(services.FAILURES_BEFORE_LOCK):
            self.client.defaults["REMOTE_ADDR"] = f"10.0.0.{attempt % 3}"
            self.sign_in(password="wrong")
        User.objects.filter(pk=self.user.pk).update(account_locked=False)

        self.client.defaults["REMOTE_ADDR"] = "10.0.1.1"
        self.sign_in(password="wrong")

        self.user.refresh_from_db()
        self.assertFalse(self.user.account_locked)

    def test_06_should_block_source_when_admin_login_is_attacked(self):
        """The admin sign-in obeys the same limit."""
        User.objects.filter(pk=self.user.pk).update(is_staff=True)
        url = reverse("admin:login")
        for _ in range(services.MAX_ATTEMPTS_PER_SOURCE):
            self.client.post(url, {"username": "alice", "password": "wrong"})

        self.client.post(url, {"username": "alice", "password": PASSWORD})

        self.assertFalse(self.is_signed_in())

    @override_settings(TRUSTED_PROXY_COUNT=1)
    def test_07_should_separate_clients_when_behind_a_trusted_proxy(self):
        """One client behind the proxy does not block the others."""
        for _ in range(services.MAX_ATTEMPTS_PER_SOURCE):
            self.client.post(
                reverse("login"), {"username": "alice", "password": "wrong"}, HTTP_X_FORWARDED_FOR="203.0.113.1"
            )

        response = self.client.post(
            reverse("login"), {"username": "alice", "password": PASSWORD}, HTTP_X_FORWARDED_FOR="203.0.113.2"
        )

        self.assertRedirects(response, reverse("home"))
