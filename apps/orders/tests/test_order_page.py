"""Forms and actions.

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


class OrderPageTests(OrderViewTestCase):
    """Forms and actions.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def setUp(self):
        """Work as the administrator."""
        super().setUp()
        self.client.force_login(self.staff)

    def test_01_should_create_with_server_total_when_data_is_valid(self):
        """Price and total sent by the browser are ignored."""
        response = self.client.post(
            reverse("orders_add"),
            self.data((self.atlas, 2), total_amount="1", status="CONFIRMED", **{"items-0-unit_price": "1"}),
            HTTP_X_MODAL="1",
        )

        order = Order.objects.exclude(pk=self.order.pk).get()
        self.assertEqual(response["X-Redirect"], order.get_absolute_url())
        self.assertEqual((order.total_amount, order.status), (Decimal("60.00"), "PENDING"))
        self.assertEqual(order.created_by, self.staff)

    def test_02_should_show_error_when_no_line_is_given(self):
        """The form stays open."""
        response = self.client.post(reverse("orders_add"), self.data(), HTTP_X_MODAL="1")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(Order.objects.count(), 1)

    def test_03_should_show_error_when_product_repeats(self):
        """Caught by the formset."""
        response = self.client.post(reverse("orders_add"), self.data((self.atlas, 1), (self.atlas, 1)))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(Order.objects.count(), 1)

    def test_04_should_replace_lines_when_order_is_edited(self):
        """The existing line is changed."""
        data = self.data((self.novel, 5), initial=1, **{"items-0-id": self.order.items.get().pk})

        self.client.post(reverse("orders_edit", args=[self.order.pk]), data)

        self.order.refresh_from_db()
        self.assertEqual(self.order.total_amount, Decimal("62.50"))

    def test_05_should_confirm_when_action_is_posted(self):
        """Then editing is refused."""
        response = self.client.post(reverse("orders_confirm", args=[self.order.pk]), follow=True)

        self.assertContains(response, "has been confirmed")
        self.assertEqual(self.client.get(reverse("orders_edit", args=[self.order.pk])).status_code, 403)

    def test_06_should_refuse_when_action_is_a_get(self):
        """A link changes nothing."""
        self.assertEqual(self.client.get(reverse("orders_cancel", args=[self.order.pk])).status_code, 405)

    def test_07_should_keep_confirmed_order_when_delete_is_posted(self):
        """With a message."""
        services.confirm_order(self.order.pk)

        response = self.client.post(reverse("orders_delete", args=[self.order.pk]), follow=True)

        self.assertContains(response, "Only a pending order")
        self.assertTrue(Order.objects.filter(pk=self.order.pk).exists())

    def test_08_should_show_orders_when_customer_is_opened(self):
        """And keep a customer with orders."""
        self.assertContains(self.client.get(self.customer.get_absolute_url()), str(self.order))

        response = self.client.post(reverse("customers_delete", args=[self.customer.pk]), follow=True)

        self.assertContains(response, "has orders")

    def test_09_should_filter_when_status_is_given(self):
        """List filters."""
        response = self.client.get(reverse("orders_index"), {"status": "CANCELLED"})

        self.assertContains(response, "No orders found")


    def test_10_should_accept_when_two_products_are_swapped(self):
        """The stored lines do not count as duplicates."""
        order = services.save_order(customer=self.customer, lines=[(self.novel, 1), (self.atlas, 2)])
        first, second = order.items.all()
        data = self.data(
            (self.atlas, 1), (self.novel, 2), initial=2,
            **{"items-0-id": first.pk, "items-1-id": second.pk},
        )

        response = self.client.post(reverse("orders_edit", args=[order.pk]), data)

        self.assertRedirects(response, order.get_absolute_url())

    def test_11_should_accept_when_a_product_is_removed_and_added_again(self):
        """Same product on a new line."""
        data = self.data(
            (self.novel, 1), (self.novel, 4), initial=1,
            **{"items-0-id": self.order.items.get().pk, "items-0-DELETE": "on"},
        )

        response = self.client.post(reverse("orders_edit", args=[self.order.pk]), data)

        self.assertRedirects(response, self.order.get_absolute_url())
        self.assertEqual(self.order.items.get().quantity, 4)
