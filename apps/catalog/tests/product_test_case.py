"""Two categories and three products.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.test import TestCase

from apps.catalog.models import Category, Product


class ProductTestCase(TestCase):
    """Two categories and three products.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    @classmethod
    def setUpTestData(cls):
        """Data shared by the tests of a class."""
        cls.books = Category.objects.create(category_name="Books")
        cls.toys = Category.objects.create(category_name="Toys")
        cls.novel = Product.objects.create(
            category=cls.books, product_name="Novel", unit_price="12.00", description="Stories for the evening."
        )
        cls.atlas = Product.objects.create(category=cls.books, product_name="Atlas", unit_price="30.00")
        cls.kite = Product.objects.create(category=cls.toys, product_name="Kite", unit_price="20.00", active=False)
