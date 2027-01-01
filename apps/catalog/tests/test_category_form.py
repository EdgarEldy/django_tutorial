"""Create, update and delete.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.urls import reverse

from apps.catalog.models import Category
from apps.catalog.tests.category_test_case import CategoryTestCase


MODAL = {"HTTP_X_MODAL": "1"}


class CategoryFormTests(CategoryTestCase):
    """Create, update and delete.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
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
