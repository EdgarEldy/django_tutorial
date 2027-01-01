"""One category, two products and an empty cache.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import User
from apps.catalog.models import Category, Product


class ProductPageTestCase(TestCase):
    """One category, two products and an empty cache.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def setUp(self):
        """Create the data shared by the tests."""
        cache.clear()
        self.books = Category.objects.create(category_name="Books")
        self.novel = Product.objects.create(
            category=self.books, product_name="Novel", unit_price="12.00", description="Old text"
        )
        self.hidden = Product.objects.create(
            category=self.books, product_name="Withdrawn", unit_price="5.00", active=False
        )
        self.staff = User.objects.create_user("admin", "admin@test.local", is_staff=True, is_superuser=True)
        self.index = reverse("products_index")

    def data(self, **changes):
        """Valid form data."""
        values = {"category": self.books.pk, "product_name": "Atlas", "unit_price": "30.00", "active": "on"}
        return {**values, **changes}
