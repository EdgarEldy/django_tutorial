"""Tests of the read-only page of a role.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse

from apps.accounts.tests.factories import make_admin, make_user


class RoleDetailTests(TestCase):
    """Reading the permissions of a role.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def setUp(self):
        """The page of the USER role."""
        self.url = reverse("roles_detail", args=[Group.objects.get(name="USER").pk])

    def test_01_should_list_assigned_permissions_when_role_is_opened(self):
        """Only its own, in the modal."""
        self.client.force_login(make_admin())

        response = self.client.get(self.url, HTTP_X_MODAL="1")

        self.assertContains(response, "Can view category")
        self.assertContains(response, "Can view product")
        self.assertNotContains(response, "Can add product")
        self.assertNotContains(response, "<html")

    def test_02_should_hide_edit_button_when_change_permission_is_missing(self):
        """Reading does not allow editing."""
        self.client.force_login(make_user(permissions=["auth.view_group"]))

        response = self.client.get(self.url)

        self.assertContains(response, "Can view category")
        self.assertNotContains(response, "/edit/")

    def test_03_should_refuse_when_view_permission_is_missing(self):
        """A plain user."""
        self.client.force_login(make_user())

        self.assertEqual(self.client.get(self.url).status_code, 403)
