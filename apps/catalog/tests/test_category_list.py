"""The public list.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.auth.models import AnonymousUser
from django.test import RequestFactory
from django.urls import reverse

from apps.catalog.models import Category
from apps.catalog.tests.category_test_case import CategoryTestCase
from apps.catalog.views import CategoryListView


class CategoryListTests(CategoryTestCase):
    """The public list.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def test_01_should_list_categories_when_anonymous(self):
        """Anyone may read, without management controls."""
        response = self.client.get(reverse("categories_index"))

        self.assertContains(response, "Books")
        self.assertNotContains(response, "Create category")

    def test_02_should_filter_and_highlight_when_searching(self):
        """The search ignores case and marks the term."""
        Category.objects.create(category_name="Toys")

        response = self.client.get(reverse("categories_index"), {"search": "boo"})

        self.assertContains(response, "<mark>Boo</mark>ks")
        self.assertNotContains(response, "Toys")

    def test_03_should_paginate_when_there_are_many(self):
        """Ten rows per page, the search kept in the links."""
        Category.objects.bulk_create(Category(category_name=f"Book {i:02}") for i in range(12))

        response = self.client.get(reverse("categories_index"), {"search": "book"})

        self.assertEqual(len(response.context["categories"]), 10)
        self.assertContains(response, "search=book&amp;page=2")

    def test_04_should_render_when_view_is_called_with_a_request_factory(self):
        """The view works without the middleware."""
        request = RequestFactory().get("/categories/")
        request.user = AnonymousUser()

        response = CategoryListView.as_view()(request)

        self.assertEqual(list(response.context_data["categories"]), [self.category])

    def test_05_should_escape_when_name_holds_markup(self):
        """The highlight filter never trusts the name or the term."""
        Category.objects.create(category_name="<b>bold</b>")

        response = self.client.get(reverse("categories_index"), {"search": "<b>"})

        self.assertContains(response, "<mark>&lt;b&gt;</mark>bold")
