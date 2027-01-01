"""Without `view_order`, only one's own orders.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse

from apps.accounts.tests.factories import make_user
from apps.accounts.tests.permission import permission
from apps.orders import services
from apps.orders.tests.factories import store


SELLER = ["orders.add_order", "customers.view_customer"]


class OwnOrderTests(TestCase):
    """Without `view_order`, only one's own orders.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def setUp(self):
        """A seller and an order of someone else."""
        cache.clear()
        data = store()
        self.customer, self.novel = data["customer"], data["novel"]
        self.seller = make_user("seller", "seller@test.local", SELLER)
        self.other = services.save_order(customer=self.customer, lines=[(self.novel, 1)], author=data["staff"])
        self.own = services.save_order(customer=self.customer, lines=[(self.novel, 2)], author=self.seller)
        self.client.force_login(self.seller)

    def test_01_should_list_own_orders_only_when_view_order_is_missing(self):
        """The list is filtered."""
        response = self.client.get(reverse("orders_index"))

        self.assertContains(response, str(self.own))
        self.assertNotContains(response, str(self.other))

    def test_02_should_hide_other_orders_when_url_is_guessed(self):
        """404, on pages and actions."""
        self.assertEqual(self.client.get(self.other.get_absolute_url()).status_code, 404)
        self.seller.user_permissions.add(permission("orders.cancel_order"))

        response = self.client.post(reverse("orders_cancel", args=[self.other.pk]))

        self.assertEqual(response.status_code, 404)

    def test_03_should_see_every_order_when_view_order_is_granted(self):
        """The object rule lifts."""
        self.seller.user_permissions.add(permission("orders.view_order"))

        self.assertContains(self.client.get(reverse("orders_index")), str(self.other))

    def test_04_should_refuse_confirmation_when_permission_is_missing(self):
        """A seller creates, someone else confirms."""
        response = self.client.post(reverse("orders_confirm", args=[self.own.pk]))

        self.assertEqual(response.status_code, 403)
