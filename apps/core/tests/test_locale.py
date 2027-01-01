"""Tests of the languages and time zones.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from datetime import datetime, timezone

from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import User
from apps.customers.models import Customer


class LocaleTests(TestCase):
    """French and local time.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def setUp(self):
        """An administrator and a customer created at a known instant."""
        self.client.force_login(User.objects.create_user("admin", "admin@test.local", is_staff=True))
        customer = Customer.objects.create(
            first_name="Alice", last_name="N", telephone="123456", email="a@test.local", address="x"
        )
        Customer.objects.filter(pk=customer.pk).update(created_at=datetime(2027, 1, 1, 8, 0, tzinfo=timezone.utc))
        self.url = customer.get_absolute_url()

    def test_01_should_answer_in_french_when_browser_asks_for_it(self):
        """Interface texts and date format."""
        response = self.client.get(self.url, HTTP_ACCEPT_LANGUAGE="fr")

        self.assertContains(response, "Retour aux clients")
        self.assertContains(response, "janvier 2027")

    def test_02_should_keep_french_when_language_is_chosen(self):
        """The choice is remembered in a cookie."""
        self.client.post(reverse("set_language"), {"language": "fr", "next": self.url})

        self.assertContains(self.client.get(self.url), "Téléphone")

    def test_03_should_show_local_time_when_timezone_cookie_is_set(self):
        """08:00 UTC is 10:00 in Bujumbura."""
        self.client.cookies["timezone"] = "Africa%2FBujumbura"

        self.assertContains(self.client.get(self.url), "10 a.m.")

    def test_04_should_ignore_timezone_when_it_is_unknown(self):
        """A forged cookie does no harm."""
        self.client.cookies["timezone"] = "../etc/passwd"

        self.assertContains(self.client.get(self.url), "8 a.m.")
