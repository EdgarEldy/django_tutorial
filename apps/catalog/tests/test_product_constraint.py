"""Rules kept by the database.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.db.models import ProtectedError

from apps.catalog.models import Product
from apps.catalog.tests.product_test_case import ProductTestCase


class ProductConstraintTests(ProductTestCase):
    """Rules kept by the database.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def test_01_should_refuse_when_price_is_not_positive(self):
        """Check constraint."""
        with self.assertRaises(IntegrityError), transaction.atomic():
            Product.objects.create(category=self.books, product_name="Free", unit_price=0)

    def test_02_should_refuse_when_name_repeats_in_the_category(self):
        """Unique whatever the case, per category."""
        with self.assertRaises(ValidationError):
            Product(category=self.books, product_name="NOVEL", unit_price=1).full_clean()

        Product(category=self.toys, product_name="Novel", unit_price=1).full_clean()

    def test_03_should_protect_category_when_it_has_products(self):
        """`PROTECT`."""
        with self.assertRaises(ProtectedError):
            self.books.delete()
