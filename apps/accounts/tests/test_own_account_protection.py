"""An administrator cannot lock or delete themselves.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.test import TestCase
from django.urls import reverse

from apps.accounts.tests.factories import make_admin


class OwnAccountProtectionTests(TestCase):
    """An administrator cannot lock or delete themselves.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def setUp(self):
        """Work on one's own account."""
        self.admin = make_admin()
        self.client.force_login(self.admin)

    def test_01_should_stay_unlocked_when_own_lock_is_posted(self):
        """The fields are disabled, whatever is sent."""
        self.client.post(reverse("users_edit", args=[self.admin.pk]), {"account_locked": "on"})

        self.admin.refresh_from_db()
        self.assertFalse(self.admin.account_locked)
        self.assertEqual([g.name for g in self.admin.groups.all()], ["ADMIN"])

    def test_02_should_keep_account_when_own_deletion_is_posted(self):
        """With a message."""
        response = self.client.post(reverse("users_delete", args=[self.admin.pk]), follow=True)

        self.assertContains(response, "cannot delete your own account")
        self.assertTrue(type(self.admin).objects.filter(pk=self.admin.pk).exists())
