"""An account and empty attempt counters.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import User
from apps.accounts.tests.constants import PASSWORD


class AuthTestCase(TestCase):
    """An account and empty attempt counters.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def setUp(self):
        """Create alice and forget earlier attempts."""
        cache.clear()
        self.user = User.objects.create_user("alice", "alice@example.com", PASSWORD)

    def sign_in(self, identifier="alice", password=PASSWORD, **data):
        """Post the sign-in form."""
        return self.client.post(
            reverse("login"), {"username": identifier, "password": password, **data}
        )

    def is_signed_in(self):
        """Tell whether the client holds a session."""
        return "_auth_user_id" in self.client.session
