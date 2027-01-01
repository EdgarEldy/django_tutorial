"""Filters and details of the order and customer screens.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.urls import reverse

from apps.orders import services
from apps.orders.tests.order_view_test_case import OrderViewTestCase


class OrderScreenTests(OrderViewTestCase):
    """What the order and customer screens show.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def setUp(self):
        """Work as the administrator."""
        super().setUp()
        self.client.force_login(self.staff)

    def test_01_should_filter_when_a_product_is_chosen(self):
        """Only the orders holding the product remain."""
        url = reverse("orders_index")

        self.assertContains(self.client.get(url, {"product": self.novel.pk}), self.order.get_absolute_url())
        self.assertNotContains(self.client.get(url, {"product": self.atlas.pk}), self.order.get_absolute_url())

    def test_02_should_summarise_lines_when_order_has_several(self):
        """The first product, the number of others and all the articles."""
        services.save_order(customer=self.customer, lines=[(self.atlas, 1), (self.novel, 4)], author=self.staff)

        response = self.client.get(reverse("orders_index"))

        self.assertContains(response, "+1</td>")
        self.assertContains(response, "<td>5</td>")

    def test_03_should_offer_deletion_when_order_is_pending(self):
        """A confirmed order is cancelled, never deleted."""
        delete_url = reverse("orders_delete", args=[self.order.pk])
        self.assertContains(self.client.get(self.order.get_absolute_url()), delete_url)

        services.confirm_order(self.order.pk)

        self.assertNotContains(self.client.get(self.order.get_absolute_url()), delete_url)

    def test_04_should_total_confirmed_orders_when_customer_is_opened(self):
        """A pending order is not a purchase yet."""
        url = self.customer.get_absolute_url()
        self.assertEqual(self.client.get(url).context["confirmed_total"], 0)

        services.confirm_order(self.order.pk)

        response = self.client.get(url)
        self.assertEqual(str(response.context["confirmed_total"]), "25.00")
        self.assertContains(response, "Novel")
