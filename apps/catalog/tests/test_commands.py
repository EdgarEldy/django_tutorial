"""Tests of the sample data and the CSV export.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from io import StringIO

from django.core.management import CommandError, call_command
from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import User
from apps.catalog.models import Category, Product


class SeedTests(TestCase):
    """The `seed` command.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def test_01_should_create_once_when_run_twice(self):
        """It can be replayed."""
        call_command("seed", count=3, products=2, stdout=StringIO())
        call_command("seed", count=3, products=2, stdout=StringIO())

        self.assertEqual(Category.objects.count(), 3)
        self.assertEqual(Product.objects.count(), 6)

    def test_02_should_refuse_when_count_is_out_of_range(self):
        """At least one."""
        with self.assertRaises(CommandError):
            call_command("seed", count=0)


class FixtureTests(TestCase):
    """The sample fixture.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    fixtures = ["categories", "products"]

    def test_01_should_load_categories_when_fixture_is_used(self):
        """Ordered by name."""
        self.assertEqual(str(Category.objects.first()), "Books")
        self.assertEqual(Category.objects.count(), 5)
        self.assertEqual(Product.objects.count(), 5)


class ExportTests(TestCase):
    """CSV download.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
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
