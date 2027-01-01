"""Who may manage categories.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.urls import reverse

from apps.catalog.models import Category
from apps.catalog.tests.category_test_case import CategoryTestCase


class CategoryAccessTests(CategoryTestCase):
    """Who may manage categories.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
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
