"""Tests of the customer rules, search and reports.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.test import TestCase

from apps.customers.models import Customer


def create(**changes):
    """A valid customer, with the given differences."""
    values = {"first_name": "Alice", "last_name": "Niyonzima", "telephone": "+257 79 123 456",
              "email": "alice@example.com", "address": "Bujumbura"}
    return Customer.objects.create(**{**values, **changes})


class CustomerModelTests(TestCase):
    """Validation and uniqueness.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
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


class CustomerQueryTests(TestCase):
    """Search and the email domain report.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    @classmethod
    def setUpTestData(cls):
        """Two customers of different domains."""
        create()
        create(first_name="Bruno", last_name="Dupont", email="bruno@example.org")

    def test_01_should_match_every_word_when_searching(self):
        """Words may hit different fields."""
        self.assertEqual([c.first_name for c in Customer.objects.search("ali niyo")], ["Alice"])
        self.assertEqual(list(Customer.objects.search("alice dupont")), [])

    def test_02_should_give_same_rows_when_report_is_raw_or_orm(self):
        """Both ways agree, ignoring case."""
        raw = [c.pk for c in Customer.objects.of_email_domain_raw("Example.ORG")]
        orm = [c.pk for c in Customer.objects.of_email_domain("Example.ORG")]

        self.assertEqual((raw, len(raw)), (orm, 1))

    def test_03_should_return_nothing_when_domain_carries_sql(self):
        """The parameter is data."""
        self.assertEqual(list(Customer.objects.of_email_domain_raw("x' OR '1'='1")), [])
