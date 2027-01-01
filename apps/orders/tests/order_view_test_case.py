"""The store, one pending order and an empty cache.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.core.cache import cache
from django.test import TestCase

from apps.orders import services
from apps.orders.tests.factories import store


class OrderViewTestCase(TestCase):
    """The store, one pending order and an empty cache.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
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
