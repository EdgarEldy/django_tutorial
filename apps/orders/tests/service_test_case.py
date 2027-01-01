"""The store and a helper to order.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.test import TestCase

from apps.orders import services
from apps.orders.tests.factories import store


class ServiceTestCase(TestCase):
    """The store and a helper to order.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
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
