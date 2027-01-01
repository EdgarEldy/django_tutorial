"""The `seed` command.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from io import StringIO

from django.core.management import CommandError, call_command
from django.test import TestCase

from apps.catalog.models import Category, Product


class SeedTests(TestCase):
    """The `seed` command.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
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
