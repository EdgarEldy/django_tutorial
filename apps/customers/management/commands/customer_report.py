"""`customer_report`: customers of one email domain.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.core.management.base import BaseCommand

from apps.customers.models import Customer


class Command(BaseCommand):
    """Print the report, from raw SQL or from the ORM, to compare them.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    help = "List the customers of an email domain."

    def add_arguments(self, parser):
        """Domain and implementation."""
        parser.add_argument("domain")
        parser.add_argument("--orm", action="store_true", help="Use the ORM instead of raw SQL.")

    def handle(self, *args, **options):
        """One line per customer."""
        query = Customer.objects.of_email_domain if options["orm"] else Customer.objects.of_email_domain_raw
        for customer in query(options["domain"]):
            self.stdout.write(f"{customer} <{customer.email}>")
