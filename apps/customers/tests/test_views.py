"""Tests of the customer pages.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import User
from apps.customers.models import Customer
from apps.customers.tests.test_models import create


class CustomerTestCase(TestCase):
    """One customer and an administrator.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def setUp(self):
        """Create the shared data."""
        self.customer = create()
        self.staff = User.objects.create_user("admin", "admin@test.local", is_staff=True)
        self.index = reverse("customers_index")
        self.urls = [
            self.index,
            reverse("customers_add"),
            self.customer.get_absolute_url(),
            reverse("customers_edit", args=[self.customer.pk]),
            reverse("customers_delete", args=[self.customer.pk]),
        ]

    def data(self, **changes):
        """Valid form data."""
        values = {"first_name": "Bruno", "last_name": "Dupont", "telephone": "06 12 34 56 78",
                  "email": "Bruno@Example.org", "address": "Lyon"}
        return {**values, **changes}


class CustomerAccessTests(CustomerTestCase):
    """Customer data is private.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def test_01_should_redirect_to_login_when_anonymous(self):
        """Every page."""
        for url in self.urls:
            with self.subTest(url=url):
                self.assertRedirects(self.client.get(url), f"{reverse('login')}?next={url}")

    def test_02_should_refuse_when_user_is_not_staff(self):
        """403."""
        self.client.force_login(User.objects.create_user("bob", "bob@test.local"))
        for url in self.urls:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 403)


class CustomerPageTests(CustomerTestCase):
    """List, forms and deletion.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def setUp(self):
        """Work as the administrator."""
        super().setUp()
        self.client.force_login(self.staff)

    def test_01_should_filter_when_searching(self):
        """On names and email."""
        self.assertContains(self.client.get(self.index, {"search": "niyon"}), "<mark>Niyon</mark>zima")
        self.assertContains(self.client.get(self.index, {"search": "zzz"}), "No customers found")

    def test_02_should_create_with_lower_case_email_when_data_is_valid(self):
        """From the modal."""
        response = self.client.post(reverse("customers_add"), self.data(), HTTP_X_MODAL="1")

        self.assertEqual(response.status_code, 204)
        self.assertTrue(Customer.objects.filter(email="bruno@example.org").exists())

    def test_03_should_show_errors_when_data_is_invalid(self):
        """Duplicate email and bad telephone."""
        response = self.client.post(
            reverse("customers_add"), self.data(email="ALICE@example.com", telephone="abc")
        )

        self.assertContains(response, "already exists")
        self.assertContains(response, "6 to 15 digits")

    def test_04_should_delete_when_posted(self):
        """A customer without orders."""
        self.client.post(reverse("customers_delete", args=[self.customer.pk]))

        self.assertFalse(Customer.objects.exists())

    def test_05_should_show_customer_when_detail_is_opened(self):
        """Every field."""
        self.assertContains(self.client.get(self.customer.get_absolute_url()), "Bujumbura")
