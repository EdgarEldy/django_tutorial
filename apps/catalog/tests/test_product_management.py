"""Forms, deletion and admin.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.auth.models import Permission
from django.urls import reverse

from apps.accounts.models import User
from apps.catalog.models import Category, Product
from apps.catalog.tests.product_page_test_case import ProductPageTestCase


class ProductManagementTests(ProductPageTestCase):
    """Forms, deletion and admin.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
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
