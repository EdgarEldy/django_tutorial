"""Signed, expiring links to a datasheet.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
import tempfile
import time
from unittest.mock import patch

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from apps.accounts.tests.factories import make_admin, make_user
from apps.catalog.datasheet_token import datasheet_token
from apps.catalog.models import Category, Product

MEDIA = tempfile.mkdtemp()


@override_settings(MEDIA_ROOT=MEDIA)
class SharedDatasheetTests(TestCase):
    """A withdrawn product shared by a link.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def setUp(self):
        """A product nobody else can see."""
        category = Category.objects.create(category_name="Books")
        self.product = Product.objects.create(
            category=category,
            product_name="Atlas",
            unit_price=10,
            active=False,
            datasheet=SimpleUploadedFile("atlas.pdf", b"%PDF-1.4 test"),
        )
        self.url = reverse("products_shared_datasheet", args=[datasheet_token(self.product)])

    def test_01_should_download_when_link_is_valid(self):
        """Without an account."""
        response = self.client.get(self.url)

        self.assertEqual(b"".join(response.streaming_content), b"%PDF-1.4 test")

    def test_02_should_answer_404_when_token_is_altered(self):
        """A changed signature."""
        self.assertEqual(self.client.get(self.url[:-3] + "xx/").status_code, 404)

    def test_03_should_answer_404_when_link_is_older_than_a_day(self):
        """Expired."""
        with patch("django.core.signing.time.time", return_value=time.time() + 25 * 60 * 60):
            self.assertEqual(self.client.get(self.url).status_code, 404)

    def test_04_should_give_link_when_user_may_change_products(self):
        """Others are refused."""
        page = reverse("products_datasheet_link", args=[self.product.pk])
        self.client.force_login(make_user())
        self.assertEqual(self.client.get(page).status_code, 403)
        self.client.force_login(make_admin())

        self.assertContains(self.client.get(page, HTTP_X_MODAL="1"), "/products/shared-datasheet/")
