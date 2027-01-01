"""Validation and uniqueness.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.test import TestCase

from apps.customers.models import Customer
from apps.customers.tests.create import create


class CustomerModelTests(TestCase):
    """Validation and uniqueness.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def test_01_should_refuse_when_telephone_is_malformed(self):
        """Letters, too few and too many digits."""
        field = Customer._meta.get_field("telephone")
        for value in ["call me", "12345", "1" * 16, "79+123456"]:
            with self.subTest(value=value), self.assertRaises(ValidationError):
                field.clean(value, None)

    def test_02_should_collapse_spaces_when_telephone_is_cleaned(self):
        """The custom field normalises."""
        field = Customer._meta.get_field("telephone")

        self.assertEqual(field.clean("+257  79 123   456", None), "+257 79 123 456")

    def test_03_should_refuse_when_email_differs_only_by_case(self):
        """Database constraint."""
        create()

        with self.assertRaises(IntegrityError):
            create(email="ALICE@example.com")
