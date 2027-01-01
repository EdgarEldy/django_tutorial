"""Tests of the category pages and their modal behaviour.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.auth.models import AnonymousUser
from django.test import RequestFactory, TestCase
from django.urls import reverse

from apps.accounts.models import User
from apps.catalog.models import Category
from apps.catalog.views import CategoryListView

MODAL = {"HTTP_X_MODAL": "1"}


class CategoryTestCase(TestCase):
    """One category, one administrator and one ordinary user.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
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


class CategoryListTests(CategoryTestCase):
    """The public list.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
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


class CategoryAccessTests(CategoryTestCase):
    """Who may manage categories.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def test_01_should_redirect_to_login_when_anonymous(self):
        """Forms need an account."""
        for url in self.urls:
            with self.subTest(url=url):
                self.assertRedirects(self.client.get(url), f"{reverse('login')}?next={url}")

    def test_02_should_refuse_when_user_is_not_staff(self):
        """403 for an ordinary account, on GET and POST."""
        self.client.force_login(self.user)
        for url in [*self.urls, reverse("categories_export")]:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 403)
        for url in self.urls:
            with self.subTest(url=url):
                self.assertEqual(self.client.post(url, {"category_name": "X"}).status_code, 403)
        self.assertTrue(Category.objects.filter(category_name="Books").exists())


class CategoryFormTests(CategoryTestCase):
    """Create, update and delete.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def setUp(self):
        """Work as the administrator."""
        super().setUp()
        self.client.force_login(self.staff)
        self.index = reverse("categories_index")

    def test_01_should_create_and_redirect_when_data_is_valid(self):
        """Full page submission, without JavaScript."""
        response = self.client.post(reverse("categories_add"), {"category_name": "Toys"}, follow=True)

        self.assertRedirects(response, self.index)
        self.assertContains(response, "has been created")

    def test_02_should_answer_204_when_modal_submission_is_valid(self):
        """The modal is told where to go."""
        response = self.client.post(reverse("categories_add"), {"category_name": "Toys"}, **MODAL)

        self.assertEqual(response.status_code, 204)
        self.assertEqual(response["X-Redirect"], self.index)

    def test_03_should_show_errors_when_name_exists_in_another_case(self):
        """The form stays open with status 200."""
        response = self.client.post(reverse("categories_add"), {"category_name": "BOOKS"}, **MODAL)

        self.assertContains(response, "already exists")
        self.assertEqual(Category.objects.count(), 1)

    def test_04_should_show_errors_when_name_is_blank(self):
        """The name is required."""
        response = self.client.post(reverse("categories_add"), {"category_name": "  "}, **MODAL)

        self.assertContains(response, "This field is required")

    def test_05_should_return_fragment_or_page_when_form_is_opened(self):
        """The same URL serves both."""
        url = reverse("categories_add")

        self.assertNotContains(self.client.get(url, **MODAL), "<html")
        self.assertContains(self.client.get(url), "<html")

    def test_06_should_update_when_data_is_valid(self):
        """The name changes."""
        self.client.post(reverse("categories_edit", args=[self.category.pk]), {"category_name": "Novels"})

        self.category.refresh_from_db()
        self.assertEqual(self.category.category_name, "Novels")

    def test_07_should_return_404_when_category_is_unknown(self):
        """Nothing to edit."""
        self.assertEqual(self.client.get(reverse("categories_edit", args=[9999])).status_code, 404)

    def test_08_should_keep_category_when_delete_is_opened(self):
        """A GET only asks for confirmation."""
        response = self.client.get(reverse("categories_delete", args=[self.category.pk]), **MODAL)

        self.assertContains(response, "cannot be undone")
        self.assertTrue(Category.objects.filter(pk=self.category.pk).exists())

    def test_09_should_delete_when_posted(self):
        """The deletion itself."""
        response = self.client.post(reverse("categories_delete", args=[self.category.pk]))

        self.assertRedirects(response, self.index)
        self.assertFalse(Category.objects.exists())
