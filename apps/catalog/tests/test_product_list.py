"""The public list.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.core.cache import cache
from django.db import connection
from django.test.utils import CaptureQueriesContext

from apps.catalog.models import Category, Product
from apps.catalog.tests.product_page_test_case import ProductPageTestCase


class ProductListTests(ProductPageTestCase):
    """The public list.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def test_01_should_hide_inactive_products_when_anonymous(self):
        """Only administrators see them."""
        self.assertNotContains(self.client.get(self.index), "Withdrawn")

        self.client.force_login(self.staff)

        self.assertContains(self.client.get(self.index), "Withdrawn")

    def test_02_should_report_error_when_filter_is_invalid(self):
        """The list is still shown."""
        response = self.client.get(self.index, {"min_price": "10", "max_price": "1"})

        self.assertContains(response, "lower than the minimum")

    def test_03_should_use_a_constant_number_of_queries_when_rows_grow(self):
        """`select_related` avoids one query per row."""
        with CaptureQueriesContext(connection) as small:
            self.client.get(self.index)
        for number in range(5):
            category = Category.objects.create(category_name=f"C{number}")
            Product.objects.create(category=category, product_name="Item", unit_price=1)
        cache.clear()

        with self.assertNumQueries(len(small.captured_queries)):
            self.client.get(self.index)

    def test_04_should_refresh_statistics_when_a_product_changes(self):
        """The cached figures are invalidated by the signal."""
        self.assertContains(self.client.get(self.index), "1 active product,")

        Product.objects.create(category=self.books, product_name="Atlas", unit_price="30.00")

        self.assertContains(self.client.get(self.index), "2 active products, average price 21.00")
