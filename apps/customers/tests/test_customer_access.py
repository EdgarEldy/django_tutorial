"""Customer data is private.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.urls import reverse

from apps.accounts.models import User
from apps.customers.tests.customer_test_case import CustomerTestCase


class CustomerAccessTests(CustomerTestCase):
    """Customer data is private.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def test_01_should_redirect_to_login_when_anonymous(self):
        """Every page."""
        for url in self.urls:
            with self.subTest(url=url):
                self.assertRedirects(self.client.get(url), f"{reverse('login')}?next={url}")

    def test_02_should_refuse_when_user_is_not_staff(self):
        """403."""
        self.client.force_login(User.objects.create_user("bob", "bob@test.local"))
        for url in self.urls:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 403)
