"""Creation and change.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from decimal import Decimal
from unittest.mock import patch

from django.core.exceptions import ValidationError

from apps.orders import services
from apps.orders.models import Order, OrderItem
from apps.orders.tests.service_test_case import ServiceTestCase


class SaveOrderTests(ServiceTestCase):
    """Creation and change.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def test_01_should_compute_total_when_order_is_created(self):
        """Decimal arithmetic."""
        order = self.order((self.novel, 3), (self.atlas, 1))

        self.assertEqual(order.total_amount, Decimal("67.50"))
        self.assertEqual(order.status, Order.Status.PENDING)
        self.assertEqual([e.action for e in order.history.all()], ["created"])

    def test_02_should_keep_price_when_product_price_changes(self):
        """The price is a snapshot, also after an edit."""
        order = self.order((self.novel, 1))
        self.novel.unit_price = Decimal("99.00")
        self.novel.save()

        services.save_order(customer=self.customer, lines=[(self.novel, 2), (self.atlas, 1)], order=order)

        order.refresh_from_db()
        self.assertEqual(order.total_amount, Decimal("55.00"))

    def test_03_should_refuse_when_order_is_empty(self):
        """At least one line."""
        with self.assertRaises(ValidationError):
            services.save_order(customer=self.customer, lines=[])

    def test_04_should_refuse_when_quantity_or_product_is_wrong(self):
        """Zero, duplicate and inactive."""
        self.atlas.active = False
        self.atlas.save()
        for lines in ([(self.novel, 0)], [(self.novel, 1), (self.novel, 1)], [(self.atlas, 1)]):
            with self.subTest(lines=lines), self.assertRaises(ValidationError):
                self.order(*lines)
        self.assertFalse(Order.objects.exists())

    def test_05_should_save_nothing_when_a_line_fails(self):
        """One transaction."""
        with patch.object(OrderItem.objects, "bulk_create", side_effect=RuntimeError):
            with self.assertRaises(RuntimeError):
                self.order()

        self.assertFalse(Order.objects.exists())


    def test_06_should_name_the_product_when_it_became_inactive(self):
        """On an order that already holds it."""
        order = self.order((self.novel, 1))
        self.novel.active = False
        self.novel.save()

        with self.assertRaisesMessage(ValidationError, "Novel"):
            services.save_order(customer=self.customer, lines=[(self.novel, 2)], order=order)
        with self.assertRaisesMessage(ValidationError, "Novel"):
            services.confirm_order(order.pk)
