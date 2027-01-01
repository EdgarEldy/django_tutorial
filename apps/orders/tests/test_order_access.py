"""Orders are as private as customers.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.urls import reverse

from apps.accounts.models import User
from apps.orders.tests.order_view_test_case import OrderViewTestCase


class OrderAccessTests(OrderViewTestCase):
    """Orders are as private as customers.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def urls(self):
        """Pages reachable by GET."""
        pk = self.order.pk
        return [reverse("orders_index"), reverse("orders_add"), reverse("orders_summary"),
                reverse("orders_detail", args=[pk]), reverse("orders_edit", args=[pk]),
                reverse("orders_delete", args=[pk])]

    def test_01_should_redirect_to_login_when_anonymous(self):
        """Every page."""
        for url in self.urls():
            with self.subTest(url=url):
                self.assertRedirects(self.client.get(url), f"{reverse('login')}?next={url}")

    def test_02_should_refuse_when_user_has_no_permission(self):
        """The list is empty, other pages are refused or unknown."""
        self.client.force_login(User.objects.create_user("bob", "bob@test.local"))
        index, add, summary, detail, edit_url, delete = self.urls()
        self.assertContains(self.client.get(index), "No orders found")
        self.assertEqual(self.client.get(detail).status_code, 404)
        for url in (add, summary, edit_url, delete):
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 403)
        for name in ["orders_confirm", "orders_cancel"]:
            self.assertEqual(self.client.post(reverse(name, args=[self.order.pk])).status_code, 403)
