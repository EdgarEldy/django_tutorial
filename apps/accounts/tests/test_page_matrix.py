"""Each role on each page.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse

from apps.accounts.tests.factories import make_user
from apps.orders import services
from apps.orders.tests.factories import store


class PageMatrixTests(TestCase):
    """Each role on each page.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    @classmethod
    def setUpTestData(cls):
        """One object of each kind, and the accounts."""
        data = store()
        cls.admin = data["staff"]
        cls.admin.is_superuser = False
        cls.admin.save()
        cls.admin.groups.add(Group.objects.get(name="ADMIN"))
        cls.user = make_user()
        order = services.save_order(customer=data["customer"], lines=[(data["novel"], 1)], author=cls.admin)
        category, product, customer = data["novel"].category, data["novel"], data["customer"]
        role = Group.objects.get(name="USER")
        cls.public = [reverse("categories_index"), reverse("products_index"),
                      category.get_absolute_url(), product.get_absolute_url()]
        cls.restricted = [
            reverse("categories_add"), reverse("categories_export"),
            reverse("categories_edit", args=[category.pk]), reverse("categories_delete", args=[category.pk]),
            reverse("products_add"), reverse("products_edit", args=[product.pk]),
            reverse("products_delete", args=[product.pk]),
            reverse("customers_index"), reverse("customers_add"), customer.get_absolute_url(),
            reverse("customers_edit", args=[customer.pk]), reverse("customers_delete", args=[customer.pk]),
            reverse("orders_add"), reverse("orders_summary"), reverse("orders_edit", args=[order.pk]),
            reverse("orders_delete", args=[order.pk]),
            reverse("roles_index"), reverse("roles_add"), reverse("roles_edit", args=[role.pk]),
            reverse("roles_delete", args=[role.pk]), reverse("permissions_index"),
        ]

    def statuses(self, urls):
        """Status of each page."""
        return {url: self.client.get(url).status_code for url in urls}

    def test_01_should_open_public_pages_when_anonymous(self):
        """The others ask to sign in."""
        self.assertEqual(set(self.statuses(self.public).values()), {200})
        self.assertEqual(set(self.statuses(self.restricted).values()), {302})

    def test_02_should_refuse_restricted_pages_when_role_is_user(self):
        """403 everywhere."""
        self.client.force_login(self.user)

        self.assertEqual(self.statuses(self.restricted), dict.fromkeys(self.restricted, 403))

    def test_03_should_open_every_page_when_role_is_admin(self):
        """Through the group only."""
        self.client.force_login(self.admin)
        urls = [*self.public, *self.restricted]

        self.assertEqual(self.statuses(urls), dict.fromkeys(urls, 200))

    def test_04_should_hide_actions_when_role_is_user(self):
        """No button leads to a 403."""
        self.client.force_login(self.user)
        for url in [reverse("categories_index"), reverse("products_index"), reverse("orders_index")]:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertNotContains(response, "data-modal>")
                self.assertNotContains(response, reverse("customers_index"))
                self.assertNotContains(response, reverse("roles_index"))
