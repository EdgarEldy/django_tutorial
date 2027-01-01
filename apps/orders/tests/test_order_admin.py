"""Back office.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from decimal import Decimal

from django.urls import reverse

from apps.orders import services
from apps.orders.models import Order
from apps.orders.tests.order_view_test_case import OrderViewTestCase


class OrderAdminTests(OrderViewTestCase):
    """Back office.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def setUp(self):
        """Work as the superuser."""
        super().setUp()
        self.client.force_login(self.staff)

    def test_01_should_price_lines_and_total_when_added_in_admin(self):
        """The inline has no price field."""
        self.client.post(
            reverse("admin:orders_order_add"),
            self.data((self.atlas, 2), **{"items-MIN_NUM_FORMS": "1"}),
        )

        order = Order.objects.exclude(pk=self.order.pk).get()
        self.assertEqual(order.total_amount, Decimal("60.00"))

    def test_02_should_be_read_only_when_order_is_closed(self):
        """A confirmed order cannot be changed."""
        services.confirm_order(self.order.pk)

        response = self.client.post(reverse("admin:orders_order_change", args=[self.order.pk]), {})

        self.assertEqual(response.status_code, 403)

    def change(self, quantity):
        """Post the admin form of the pending order with one line."""
        item = self.order.items.get()
        data = self.data(
            (self.novel, quantity), initial=1,
            **{"items-MIN_NUM_FORMS": "1", "items-0-id": item.pk, "items-0-order": self.order.pk},
        )
        return self.client.post(reverse("admin:orders_order_change", args=[self.order.pk]), data)

    def test_03_should_record_history_when_admin_changes_an_order(self):
        """The row is locked and the change is kept."""
        self.assertEqual(self.change(3).status_code, 302)

        self.order.refresh_from_db()
        self.assertEqual(self.order.total_amount, Decimal("37.50"))
        self.assertEqual([e.action for e in self.order.history.all()], ["created", "updated"])

    def test_04_should_refuse_when_admin_quantity_is_too_large(self):
        """The limits of the services apply."""
        self.assertContains(self.change(20000), "between 1 and 10000")

    def test_05_should_refuse_when_a_line_holds_an_inactive_product(self):
        """Named in the error."""
        self.novel.active = False
        self.novel.save()

        self.assertContains(self.change(3), "cannot be ordered: Novel")
