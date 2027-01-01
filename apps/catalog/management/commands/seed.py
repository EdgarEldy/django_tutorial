"""`seed`: sample data for development.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from decimal import Decimal

from django.core.management.base import BaseCommand, CommandError

from apps.catalog.models import Category, Product


class Command(BaseCommand):
    """Create numbered sample categories and products; running it again adds nothing.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    help = "Create sample categories and products."

    def add_arguments(self, parser):
        """Number of categories wanted, and of products in each."""
        parser.add_argument("--count", type=int, default=10)
        parser.add_argument("--products", type=int, default=3)

    def handle(self, *args, **options):
        """Create the missing ones."""
        count, per_category = options["count"], options["products"]
        if not 1 <= count <= 1000:
            raise CommandError("--count must be between 1 and 1000.")
        if not 0 <= per_category <= 100:
            raise CommandError("--products must be between 0 and 100.")
        categories = products = 0
        for number in range(1, count + 1):
            category, is_new = Category.objects.get_or_create(category_name=f"Sample category {number:03}")
            categories += is_new
            for item in range(1, per_category + 1):
                _, is_new = Product.objects.get_or_create(
                    category=category,
                    product_name=f"Sample product {number:03}-{item:02}",
                    defaults={"unit_price": Decimal(number * 10 + item), "description": "A sample article."},
                )
                products += is_new
        self.stdout.write(self.style.SUCCESS(f"{categories} categories and {products} products created."))
