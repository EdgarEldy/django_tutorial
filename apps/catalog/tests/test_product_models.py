"""Tests of the product constraints and queries.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.db.models import ProtectedError
from django.test import TestCase

from apps.catalog.models import Category, Product


class ProductTestCase(TestCase):
    """Two categories and three products.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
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


class ProductConstraintTests(ProductTestCase):
    """Rules kept by the database.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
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


class ProductQueryTests(ProductTestCase):
    """Filters, ranking and aggregates.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def names(self, **criteria):
        """Names returned by the filters."""
        return [p.product_name for p in Product.objects.filtered(**criteria)]

    def test_01_should_combine_criteria_when_several_are_given(self):
        """Category, name and price range."""
        self.assertEqual(self.names(category=self.books, name="o", min_price=10, max_price=15), ["Novel"])

    def test_02_should_order_by_price_when_asked(self):
        """Both directions; an unknown order falls back to the name."""
        self.assertEqual(self.names(ordering="price"), ["Novel", "Kite", "Atlas"])
        self.assertEqual(self.names(ordering="-price"), ["Atlas", "Kite", "Novel"])
        self.assertEqual(self.names(ordering="pk; drop table"), ["Atlas", "Kite", "Novel"])

    def test_03_should_match_word_forms_when_searching_the_text(self):
        """Full-text search understands plurals."""
        self.assertEqual(self.names(q="story"), ["Novel"])

    def test_04_should_rank_inside_the_category_when_ranked(self):
        """Window function."""
        ranks = {p.product_name: p.price_rank for p in Product.objects.with_price_rank()}

        self.assertEqual(ranks, {"Atlas": 1, "Novel": 2, "Kite": 1})

    def test_05_should_summarise_when_categories_are_annotated(self):
        """Count, value and most expensive active product."""
        books = Category.objects.with_product_count().with_top_product().get(pk=self.books.pk)
        toys = Category.objects.with_top_product().get(pk=self.toys.pk)

        self.assertEqual((books.product_count, books.product_value), (2, Decimal("42.00")))
        self.assertEqual((books.top_product, toys.top_product), ("Atlas", None))

    def test_06_should_raise_every_price_when_updated_in_bulk(self):
        """`F` expression."""
        Product.objects.filter(category=self.books).raise_prices(10)

        self.novel.refresh_from_db()
        self.assertEqual(self.novel.unit_price, Decimal("13.20"))
