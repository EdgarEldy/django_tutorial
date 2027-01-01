"""The public page and the category page.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.urls import reverse

from apps.catalog.models import Product
from apps.catalog.tests.product_page_test_case import ProductPageTestCase


class ProductDetailTests(ProductPageTestCase):
    """The public page and the category page.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def test_01_should_return_404_when_product_is_inactive(self):
        """For visitors only."""
        url = self.hidden.get_absolute_url()
        self.assertEqual(self.client.get(url).status_code, 404)

        self.client.force_login(self.staff)

        self.assertEqual(self.client.get(url).status_code, 200)

    def test_02_should_answer_304_when_nothing_changed(self):
        """`ETag`."""
        url = self.novel.get_absolute_url()
        self.client.get(url)
        etag = self.client.get(url)["ETag"]

        self.assertEqual(self.client.get(url, HTTP_IF_NONE_MATCH=etag).status_code, 304)

    def test_03_should_send_new_page_when_product_changed(self):
        """A new tag and a fresh description despite the fragment cache."""
        url = self.novel.get_absolute_url()
        self.client.get(url)
        etag = self.client.get(url)["ETag"]
        self.novel.description = "New text"
        self.novel.save()

        response = self.client.get(url, HTTP_IF_NONE_MATCH=etag)

        self.assertContains(response, "New text")

    def test_04_should_list_ranked_products_when_category_is_opened(self):
        """Public category page."""
        response = self.client.get(self.books.get_absolute_url())

        self.assertContains(response, "Novel")
        self.assertNotContains(response, "Withdrawn")

    def test_05_should_count_only_active_products_when_anonymous(self):
        """The figures do not reveal a withdrawn price."""
        response = self.client.get(self.books.get_absolute_url())

        self.assertContains(response, "1 product, total price 12.00")

    def test_06_should_send_new_page_when_prices_were_raised(self):
        """A bulk update also changes the tag."""
        url = self.novel.get_absolute_url()
        self.client.get(url)
        etag = self.client.get(url)["ETag"]
        Product.objects.filter(pk=self.novel.pk).raise_prices(10)

        self.assertContains(self.client.get(url, HTTP_IF_NONE_MATCH=etag), "13.20")

    def test_07_should_offer_deletion_when_staff_opens_a_product(self):
        """The page of a product leads to its deletion, for administrators only."""
        url = self.novel.get_absolute_url()
        delete_url = reverse("products_delete", args=[self.novel.pk])
        self.assertNotContains(self.client.get(url), delete_url)

        self.client.force_login(self.staff)

        self.assertContains(self.client.get(url), delete_url)

    def test_08_should_describe_products_when_category_is_opened(self):
        """Status and description of each product, and the date of the category."""
        Product.objects.filter(pk=self.novel.pk).update(description="A long story")

        response = self.client.get(self.books.get_absolute_url())

        self.assertContains(response, "A long story")
        self.assertContains(response, "Active")
        self.assertContains(response, "created ")
