"""Administrators are told about locked accounts.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.core import mail
from django.test import RequestFactory, override_settings

from apps.accounts import services
from apps.accounts.tests.auth_test_case import AuthTestCase


class LockNotificationTests(AuthTestCase):
    """`mail_admins` on a lock.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    @override_settings(ADMINS=[("Ops", "ops@example.com")])
    def test_01_should_mail_admins_when_account_gets_locked(self):
        """After failures from several addresses."""
        factory = RequestFactory()
        for attempt in range(services.FAILURES_BEFORE_LOCK):
            request = factory.post("/", REMOTE_ADDR=f"10.0.0.{attempt % 4}")
            services.record_failure(request, "alice")

        self.assertEqual([m.to for m in mail.outbox], [["ops@example.com"]])
        self.assertIn("alice", mail.outbox[0].body)
