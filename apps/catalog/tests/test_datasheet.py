"""Upload and download.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
import tempfile

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from django.urls import reverse

from apps.catalog.models import Product
from apps.catalog.tests.product_page_test_case import ProductPageTestCase


@override_settings(MEDIA_ROOT=tempfile.mkdtemp())
class DatasheetTests(ProductPageTestCase):
    """Upload and download.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def upload(self, content, name="sheet.pdf"):
        """Create a product with a file, as the administrator."""
        self.client.force_login(self.staff)
        file = SimpleUploadedFile(name, content, content_type="application/pdf")
        return self.client.post(reverse("products_add"), self.data(datasheet=file))

    def test_01_should_serve_file_when_upload_is_a_pdf(self):
        """Downloaded as an attachment, even by a visitor."""
        self.assertRedirects(self.upload(b"%PDF-1.4 test"), self.index)
        product = Product.objects.get(product_name="Atlas")
        self.client.logout()

        response = self.client.get(reverse("products_datasheet", args=[product.pk]))

        self.assertIn("attachment", response["Content-Disposition"])
        self.assertEqual(b"".join(response.streaming_content), b"%PDF-1.4 test")

    def test_02_should_refuse_when_content_is_not_a_pdf(self):
        """The extension is not enough."""
        self.assertContains(self.upload(b"<html></html>"), "not a PDF")

    def test_03_should_refuse_when_file_is_too_large(self):
        """Size limit."""
        self.assertContains(self.upload(b"%PDF-" + b"0" * (2 * 1024 * 1024)), "must not exceed")

    def test_04_should_return_404_when_there_is_no_file(self):
        """Nothing to download."""
        url = reverse("products_datasheet", args=[self.novel.pk])

        self.assertEqual(self.client.get(url).status_code, 404)

    def stored_product(self):
        """Upload a file and return its product."""
        self.upload(b"%PDF-1.4 test")
        return Product.objects.get(product_name="Atlas")

    def test_05_should_delete_former_file_when_replaced(self):
        """No orphan stays on the disk."""
        product = self.stored_product()
        storage, former = product.datasheet.storage, product.datasheet.name
        file = SimpleUploadedFile("new.pdf", b"%PDF-1.4 new")

        with self.captureOnCommitCallbacks(execute=True):
            self.client.post(reverse("products_edit", args=[product.pk]), self.data(datasheet=file))

        self.assertFalse(storage.exists(former))

    def test_06_should_remove_file_when_asked(self):
        """The datasheet can be withdrawn."""
        product = self.stored_product()
        storage, former = product.datasheet.storage, product.datasheet.name

        with self.captureOnCommitCallbacks(execute=True):
            self.client.post(reverse("products_edit", args=[product.pk]), self.data(remove_datasheet="on"))

        product.refresh_from_db()
        self.assertFalse(product.datasheet)
        self.assertFalse(storage.exists(former))

    def test_07_should_still_edit_when_file_is_missing(self):
        """A lost file does not block the product."""
        product = self.stored_product()
        product.datasheet.storage.delete(product.datasheet.name)

        response = self.client.post(reverse("products_edit", args=[product.pk]), self.data(unit_price="31.00"))

        self.assertRedirects(response, self.index)
