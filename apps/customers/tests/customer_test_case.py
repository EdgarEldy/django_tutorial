"""One customer and an administrator.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import User
from apps.customers.tests.create import create


class CustomerTestCase(TestCase):
    """One customer and an administrator.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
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
