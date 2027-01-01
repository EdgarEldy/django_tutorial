"""A valid customer, with the given differences.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from apps.customers.models import Customer


def create(**changes):
    """A valid customer, with the given differences."""
    values = {"first_name": "Alice", "last_name": "Niyonzima", "telephone": "+257 79 123 456",
              "email": "alice@example.com", "address": "Bujumbura"}
    return Customer.objects.create(**{**values, **changes})
