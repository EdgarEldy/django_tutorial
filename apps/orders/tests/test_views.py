"""Tests of the order pages, the admin, the summary and the dashboard.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from decimal import Decimal

from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import User
from apps.orders import services
from apps.orders.models import Order
from apps.orders.tests.factories import store


class OrderViewTestCase(TestCase):
    """The store, one pending order and an empty cache.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def setUp(self):
        """Create the shared data."""
        cache.clear()
        for name, value in store().items():
            setattr(self, name, value)
        self.order = services.save_order(customer=self.customer, lines=[(self.novel, 2)], author=self.staff)

    def data(self, *lines, initial=0, **extra):
        """Form data with the management form of the formset."""
        data = {
            "customer": self.customer.pk,
            "items-TOTAL_FORMS": str(len(lines)),
            "items-INITIAL_FORMS": str(initial),
            **extra,
        }
        for number, (product, quantity) in enumerate(lines):
            data[f"items-{number}-product"] = product.pk
            data[f"items-{number}-quantity"] = quantity
        return data


class OrderAccessTests(OrderViewTestCase):
    """Orders are as private as customers.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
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

    def test_02_should_refuse_when_user_is_not_staff(self):
        """Pages and actions."""
        self.client.force_login(User.objects.create_user("bob", "bob@test.local"))
        for url in self.urls():
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 403)
        for name in ["orders_confirm", "orders_cancel"]:
            self.assertEqual(self.client.post(reverse(name, args=[self.order.pk])).status_code, 403)


class OrderPageTests(OrderViewTestCase):
    """Forms and actions.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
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


class OrderAdminTests(OrderViewTestCase):
    """Back office.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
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


class SummaryAndDashboardTests(OrderViewTestCase):
    """Figures.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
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

        self.assertNotContains(self.client.get("/"), "Revenue")
