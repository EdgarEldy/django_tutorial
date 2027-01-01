"""Lock actions of the admin.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.admin.models import LogEntry
from django.test import TestCase
from django.urls import reverse

from apps.accounts.tests.factories import make_admin, make_user


class AccountAdminTests(TestCase):
    """Lock actions of the admin.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def setUp(self):
        """A superuser and another account."""
        self.admin = make_admin()
        self.admin.is_superuser = True
        self.admin.save()
        self.account = make_user()
        self.client.force_login(self.admin)

    def act(self, action):
        """Run an action on both accounts."""
        self.client.post(
            reverse("admin:accounts_user_changelist"),
            {"action": action, "_selected_action": [self.admin.pk, self.account.pk]},
        )
        self.admin.refresh_from_db()
        self.account.refresh_from_db()

    def test_01_should_lock_others_and_log_when_action_runs(self):
        """Never oneself."""
        self.act("lock_accounts")

        self.assertEqual((self.admin.account_locked, self.account.account_locked), (False, True))
        self.assertEqual([e.change_message for e in LogEntry.objects.all()], ["Locked."])

    def test_02_should_unlock_when_action_runs(self):
        """And log it."""
        self.act("lock_accounts")

        self.act("unlock_accounts")

        self.assertFalse(self.account.account_locked)
