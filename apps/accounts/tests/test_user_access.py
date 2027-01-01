"""Who reaches the user pages.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.test import TestCase
from django.urls import reverse

from apps.accounts.tests.factories import make_admin, make_user


class UserAccessTests(TestCase):
    """Who reaches the user pages.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def setUp(self):
        """One account to manage."""
        self.account = make_user()
        self.urls = [
            reverse("users_index"),
            reverse("users_edit", args=[self.account.pk]),
            reverse("users_delete", args=[self.account.pk]),
        ]

    def test_01_should_redirect_when_anonymous(self):
        """Sign in first."""
        for url in self.urls:
            self.assertEqual(self.client.get(url).status_code, 302)

    def test_02_should_refuse_when_role_is_user(self):
        """403 everywhere."""
        self.client.force_login(self.account)
        for url in self.urls:
            self.assertEqual(self.client.get(url).status_code, 403)

    def test_03_should_open_when_role_is_admin(self):
        """Through the role only."""
        self.client.force_login(make_admin())
        for url in self.urls:
            self.assertEqual(self.client.get(url).status_code, 200)
