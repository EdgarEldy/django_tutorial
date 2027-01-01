"""`seed`: sample data for development.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.core.management.base import BaseCommand, CommandError

from apps.catalog.models import Category


class Command(BaseCommand):
    """Create numbered sample categories; running it again adds nothing.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    help = "Create sample categories."

    def add_arguments(self, parser):
        """Number of categories wanted."""
        parser.add_argument("--count", type=int, default=10)

    def handle(self, *args, **options):
        """Create the missing ones."""
        count = options["count"]
        if not 1 <= count <= 1000:
            raise CommandError("--count must be between 1 and 1000.")
        created = 0
        for number in range(1, count + 1):
            _, is_new = Category.objects.get_or_create(category_name=f"Sample category {number:03}")
            created += is_new
        self.stdout.write(self.style.SUCCESS(f"{created} categories created."))
