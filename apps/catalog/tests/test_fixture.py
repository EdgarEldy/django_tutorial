"""The sample fixture.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.test import TestCase

from apps.catalog.models import Category, Product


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
