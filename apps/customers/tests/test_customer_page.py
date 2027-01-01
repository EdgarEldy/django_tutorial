"""List, forms and deletion.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.urls import reverse

from apps.customers.models import Customer
from apps.customers.tests.customer_test_case import CustomerTestCase


class CustomerPageTests(CustomerTestCase):
    """List, forms and deletion.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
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

    def test_06_should_show_address_when_customers_are_listed(self):
        """The list shows where each customer lives."""
        self.assertContains(self.client.get(self.index), "Bujumbura")
