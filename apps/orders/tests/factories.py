"""Test data of the orders.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from apps.accounts.models import User
from apps.catalog.models import Category, Product
from apps.customers.models import Customer


def store():
    """A customer, an administrator and two active products."""
    category = Category.objects.create(category_name="Books")
    return {
        "customer": Customer.objects.create(
            first_name="Alice", last_name="N", telephone="123456", email="alice@test.local", address="x"
        ),
        "staff": User.objects.create_user(
            "admin", "admin@test.local", is_staff=True, is_superuser=True
        ),
        "novel": Product.objects.create(category=category, product_name="Novel", unit_price="12.50"),
        "atlas": Product.objects.create(category=category, product_name="Atlas", unit_price="30.00"),
    }
