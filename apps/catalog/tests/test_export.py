"""CSV download.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import User
from apps.catalog.models import Category


class ExportTests(TestCase):
    """CSV download.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def test_01_should_stream_safe_csv_when_user_is_staff(self):
        """A formula is neutralised."""
        Category.objects.create(category_name="=1+1")
        self.client.force_login(User.objects.create_user("admin", "admin@test.local", is_staff=True))

        response = self.client.get(reverse("categories_export"))

        self.assertTrue(response.streaming)
        self.assertIn("'=1+1", b"".join(response.streaming_content).decode())
