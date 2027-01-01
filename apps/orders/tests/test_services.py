"""Tests of the business rules of the orders.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from decimal import Decimal
from unittest.mock import patch

from django.core import mail
from django.core.exceptions import ValidationError
from django.db import connection
from django.db.models import ProtectedError
from django.test import TestCase
from django.test.utils import CaptureQueriesContext

from apps.orders import services
from apps.orders.models import Order, OrderItem, PendingOrder
from apps.orders.tests.factories import store


class ServiceTestCase(TestCase):
    """The store and a helper to order.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def setUp(self):
        """Create the shared data."""
        for name, value in store().items():
            setattr(self, name, value)

    def order(self, *lines):
        """Save an order of the given lines, two novels by default."""
        return services.save_order(customer=self.customer, lines=list(lines) or [(self.novel, 2)], author=self.staff)


class SaveOrderTests(ServiceTestCase):
    """Creation and change.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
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


class TransitionTests(ServiceTestCase):
    """Status changes, deletion and the email.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def test_01_should_email_customer_only_after_commit(self):
        """`on_commit`."""
        order = self.order()
        with self.captureOnCommitCallbacks(execute=False) as callbacks:
            services.confirm_order(order.pk, self.staff)
            self.assertEqual(len(mail.outbox), 0)
        for callback in callbacks:
            callback()

        self.assertEqual(mail.outbox[0].to, ["alice@test.local"])
        self.assertIn("25.00", mail.outbox[0].body)

    def test_02_should_follow_the_allowed_transitions_only(self):
        """Confirmed can be cancelled; cancelled is final."""
        order = self.order()
        services.confirm_order(order.pk)
        services.cancel_order(order.pk)
        for action in (services.confirm_order, services.cancel_order):
            with self.assertRaises(ValidationError):
                action(order.pk)

    def test_03_should_refuse_change_and_deletion_when_not_pending(self):
        """A confirmed order is never erased."""
        order = self.order()
        services.confirm_order(order.pk)

        with self.assertRaises(ValidationError):
            services.delete_order(order.pk)
        with self.assertRaises(ValidationError):
            services.save_order(customer=self.customer, lines=[(self.novel, 1)], order=order)

    def test_04_should_lock_the_row_when_status_changes(self):
        """`select_for_update`."""
        order = self.order()

        with CaptureQueriesContext(connection) as queries:
            services.cancel_order(order.pk)

        self.assertTrue(any("FOR UPDATE" in query["sql"] for query in queries.captured_queries))

    def test_05_should_confirm_the_others_when_one_is_refused(self):
        """Savepoints."""
        closed = self.order()
        services.cancel_order(closed.pk)
        open_order = self.order((self.atlas, 1))

        self.assertEqual(services.confirm_many([closed, open_order]), (1, 1))

    def test_06_should_protect_customer_and_product_when_ordered(self):
        """`PROTECT`."""
        self.order()
        for instance in (self.customer, self.novel):
            with self.subTest(instance=instance), self.assertRaises(ProtectedError):
                instance.delete()

    def test_07_should_list_pending_only_when_proxy_is_used(self):
        """Proxy model."""
        closed = self.order()
        services.cancel_order(closed.pk)
        open_order = self.order()

        self.assertEqual(list(PendingOrder.objects.values_list("pk", flat=True)), [open_order.pk])

    def test_08_should_report_an_error_when_order_is_gone(self):
        """Deleted by someone else in the meantime."""
        order = self.order()
        pk = order.pk
        services.delete_order(pk)

        for action in (services.confirm_order, services.cancel_order, services.delete_order):
            with self.assertRaises(ValidationError):
                action(pk)
