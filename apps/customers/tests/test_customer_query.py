"""Search and the email domain report.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.test import TestCase

from apps.customers.models import Customer
from apps.customers.tests.create import create


class CustomerQueryTests(TestCase):
    """Search and the email domain report.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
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
