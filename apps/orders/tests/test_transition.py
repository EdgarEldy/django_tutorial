"""Status changes, deletion and the email.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.core import mail
from django.core.exceptions import ValidationError
from django.db import connection
from django.db.models import ProtectedError
from django.test.utils import CaptureQueriesContext

from apps.orders import services
from apps.orders.models import PendingOrder
from apps.orders.tests.service_test_case import ServiceTestCase


class TransitionTests(ServiceTestCase):
    """Status changes, deletion and the email.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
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
