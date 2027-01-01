"""Figures.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.urls import reverse

from apps.accounts.models import User
from apps.orders import services
from apps.orders.tests.order_view_test_case import OrderViewTestCase


class SummaryAndDashboardTests(OrderViewTestCase):
    """Figures.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    async def test_01_should_answer_through_asgi_when_summary_is_read(self):
        """Asynchronous view and ORM."""
        await self.async_client.aforce_login(self.staff)

        response = await self.async_client.get(reverse("orders_summary"))

        self.assertContains(response, "25.00")

    def test_02_should_refresh_dashboard_when_an_order_is_confirmed(self):
        """Cached, then invalidated."""
        self.client.force_login(self.staff)
        self.assertContains(self.client.get("/"), "No confirmed order yet")

        services.confirm_order(self.order.pk)

        self.assertContains(self.client.get("/"), "25.00")

    def test_03_should_hide_figures_when_user_is_not_staff(self):
        """A welcome only."""
        self.client.force_login(User.objects.create_user("bob", "bob@test.local"))

        self.assertNotContains(self.client.get("/"), "Recent orders")

    def test_04_should_link_cards_and_list_recent_orders_when_staff_opens_home(self):
        """Four cards leading to their list, then the latest orders."""
        self.client.force_login(self.staff)

        response = self.client.get("/")

        for name in ("categories_index", "products_index", "customers_index", "orders_index"):
            self.assertContains(response, f'<a class="card stat" href="{reverse(name)}">')
        self.assertContains(response, self.order.get_absolute_url())
        self.assertEqual(response.context["recent_value"], self.order.total_amount)
