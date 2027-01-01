"""One category, one administrator and one ordinary user.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import User
from apps.catalog.models import Category


class CategoryTestCase(TestCase):
    """One category, one administrator and one ordinary user.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def setUp(self):
        """Create the data shared by the tests."""
        self.category = Category.objects.create(category_name="Books")
        self.staff = User.objects.create_user("admin", "admin@test.local", is_staff=True)
        self.user = User.objects.create_user("bob", "bob@test.local")
        self.urls = [
            reverse("categories_add"),
            reverse("categories_edit", args=[self.category.pk]),
            reverse("categories_delete", args=[self.category.pk]),
        ]
