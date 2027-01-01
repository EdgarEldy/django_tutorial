"""`customer_report` and the fixture.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from io import StringIO

from django.core.management import call_command
from django.test import TestCase


class ReportTests(TestCase):
    """`customer_report` and the fixture.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    fixtures = ["customers"]

    def test_01_should_list_the_domain_when_report_runs(self):
        """Raw SQL and ORM print the same lines."""
        raw, orm = StringIO(), StringIO()
        call_command("customer_report", "example.com", stdout=raw)
        call_command("customer_report", "example.com", orm=True, stdout=orm)

        self.assertEqual(raw.getvalue(), orm.getvalue())
        self.assertIn("alice@example.com", raw.getvalue())
