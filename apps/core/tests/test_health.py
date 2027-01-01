"""Tests of the health check and the dashboard.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class HealthTests(TestCase):
    """Public pages of the foundation.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """
    def test_01_should_return_ok_when_health_is_requested(self):
        """Anyone can check that the application answers."""
        response = self.client.get(reverse("health"))

        self.assertContains(response, "ok")

    def test_02_should_return_405_when_health_is_posted(self):
        """The health check is read-only."""
        self.assertEqual(self.client.post(reverse("health")).status_code, 405)

    def test_03_should_render_shopadmin_layout_when_home_is_requested(self):
        """The home page is rendered inside the layout."""
        self.client.force_login(get_user_model().objects.create_user("alice", "alice@example.com"))

        self.assertContains(self.client.get(reverse("home")), "ShopAdmin")
