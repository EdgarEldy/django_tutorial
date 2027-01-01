"""Tests of the import and report commands and of the fixture.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
import tempfile
from io import StringIO
from pathlib import Path

from django.core.management import CommandError, call_command
from django.test import TestCase

from apps.customers.models import Customer

HEADER = "first_name,last_name,telephone,email,address\n"
GOOD = "Dana,Kay,+257 79 000 000,dana@example.com,Gitega\n"
BAD = "Eli,Moe,nope,eli@example.com,Ngozi\n"


class ImportTests(TestCase):
    """`import_customers`.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def setUp(self):
        """A folder for the files."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)

    def file(self, name, rows):
        """Write a CSV file and return its path."""
        path = self.folder / name
        path.write_text(HEADER + rows, encoding="utf-8")
        return str(path)

    def test_01_should_import_when_every_row_is_valid(self):
        """All rows saved."""
        call_command("import_customers", self.file("a.csv", GOOD), stdout=StringIO())

        self.assertEqual(Customer.objects.count(), 1)

    def test_02_should_keep_nothing_of_a_file_when_one_row_is_bad(self):
        """The other file is still imported."""
        good = self.file("good.csv", GOOD.replace("dana", "fay"))
        bad = self.file("bad.csv", GOOD + BAD)
        errors = StringIO()

        with self.assertRaises(CommandError):
            call_command("import_customers", bad, good, stdout=StringIO(), stderr=errors)

        self.assertIn("bad.csv:3: telephone", errors.getvalue())
        self.assertEqual(list(Customer.objects.values_list("email", flat=True)), ["fay@example.com"])

    def test_03_should_fail_when_file_is_missing(self):
        """A clear message instead of a traceback."""
        with self.assertRaises(CommandError):
            call_command("import_customers", str(self.folder / "none.csv"), stderr=StringIO())


class ReportTests(TestCase):
    """`customer_report` and the fixture.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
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
