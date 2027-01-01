"""Tests of the product pages, files, caches and public documents.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
import tempfile

from django.contrib.auth.models import Permission
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import connection
from django.test import TestCase, override_settings
from django.test.utils import CaptureQueriesContext
from django.urls import reverse

from apps.accounts.models import User
from apps.catalog.models import Category, Product


class ProductPageTestCase(TestCase):
    """One category, two products and an empty cache.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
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


class ProductListTests(ProductPageTestCase):
    """The public list.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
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


class ProductDetailTests(ProductPageTestCase):
    """The public page and the category page.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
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


class ProductManagementTests(ProductPageTestCase):
    """Forms, deletion and admin.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def test_01_should_redirect_or_refuse_when_not_an_administrator(self):
        """Anonymous to sign-in, ordinary account 403."""
        urls = [reverse("products_add"), reverse("products_edit", args=[self.novel.pk]),
                reverse("products_delete", args=[self.novel.pk])]
        for url in urls:
            self.assertEqual(self.client.get(url).status_code, 302)
        self.client.force_login(User.objects.create_user("bob", "bob@test.local"))
        for url in urls:
            self.assertEqual(self.client.post(url, self.data()).status_code, 403)

    def test_02_should_create_when_data_is_valid(self):
        """From the modal."""
        self.client.force_login(self.staff)

        response = self.client.post(reverse("products_add"), self.data(), HTTP_X_MODAL="1")

        self.assertEqual(response.status_code, 204)
        self.assertTrue(Product.objects.filter(product_name="Atlas").exists())

    def test_03_should_show_errors_when_data_is_invalid(self):
        """Price and duplicate name."""
        self.client.force_login(self.staff)

        response = self.client.post(reverse("products_add"), self.data(product_name="novel", unit_price="0"))

        self.assertContains(response, "greater than 0")
        self.assertContains(response, "already has a product")

    def test_04_should_keep_category_when_it_has_products(self):
        """The user is told why."""
        self.client.force_login(self.staff)

        response = self.client.post(reverse("categories_delete", args=[self.books.pk]), follow=True)

        self.assertContains(response, "still has products")
        self.assertTrue(Category.objects.filter(pk=self.books.pk).exists())

    def test_05_should_delete_when_posted(self):
        """A product no order refers to."""
        self.client.force_login(self.staff)

        self.client.post(reverse("products_delete", args=[self.novel.pk]))

        self.assertFalse(Product.objects.filter(pk=self.novel.pk).exists())

    def test_06_should_raise_prices_when_admin_action_runs(self):
        """The action also refreshes the cached figures."""
        self.client.force_login(self.staff)
        self.client.get(self.index)

        self.client.post(
            reverse("admin:catalog_product_changelist"),
            {"action": "raise_prices_by_ten_percent", "_selected_action": [self.novel.pk]},
        )

        self.assertContains(self.client.get(self.index), "average price 13.20")

    def test_07_should_ignore_action_when_staff_may_only_view(self):
        """The bulk price change needs the change permission."""
        viewer = User.objects.create_user("viewer", "viewer@test.local", is_staff=True)
        viewer.user_permissions.add(Permission.objects.get(content_type__app_label="catalog", codename="view_product"))
        self.client.force_login(viewer)

        self.client.post(
            reverse("admin:catalog_product_changelist"),
            {"action": "raise_prices_by_ten_percent", "_selected_action": [self.novel.pk]},
        )

        self.novel.refresh_from_db()
        self.assertEqual(str(self.novel.unit_price), "12.00")


@override_settings(MEDIA_ROOT=tempfile.mkdtemp())
class DatasheetTests(ProductPageTestCase):
    """Upload and download.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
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


class PublicDocumentTests(ProductPageTestCase):
    """Sitemap and feed.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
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
