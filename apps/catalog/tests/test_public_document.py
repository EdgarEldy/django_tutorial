"""Sitemap and feed.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.urls import reverse

from apps.catalog.tests.product_page_test_case import ProductPageTestCase


class PublicDocumentTests(ProductPageTestCase):
    """Sitemap and feed.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def test_01_should_list_active_products_when_sitemap_is_read(self):
        """Public."""
        response = self.client.get(reverse("sitemap"))

        self.assertContains(response, self.novel.get_absolute_url())
        self.assertNotContains(response, f"/products/{self.hidden.pk}/")

    def test_02_should_publish_new_products_when_feed_is_read(self):
        """Public."""
        response = self.client.get(reverse("products_feed"))

        self.assertContains(response, "Novel")
        self.assertNotContains(response, "Withdrawn")
