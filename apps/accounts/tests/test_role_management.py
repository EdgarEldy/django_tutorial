"""The role pages.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse

from apps.accounts.tests.factories import make_admin, make_user
from apps.accounts.tests.permission import permission


class RoleManagementTests(TestCase):
    """The role pages.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def setUp(self):
        """Work as an administrator."""
        self.client.force_login(make_admin())
        self.view_customer = permission("customers.view_customer")

    def test_01_should_create_role_when_data_is_valid(self):
        """From the modal."""
        response = self.client.post(
            reverse("roles_add"), {"name": "SELLER", "permissions": [self.view_customer.pk]}, HTTP_X_MODAL="1"
        )

        self.assertEqual(response.status_code, 204)
        self.assertEqual(list(Group.objects.get(name="SELLER").permissions.all()), [self.view_customer])

    def test_02_should_keep_name_when_role_is_built_in(self):
        """Only its permissions change."""
        role = Group.objects.get(name="USER")

        self.client.post(reverse("roles_edit", args=[role.pk]), {"name": "X", "permissions": [self.view_customer.pk]})

        role.refresh_from_db()
        self.assertEqual(role.name, "USER")
        self.assertEqual(list(role.permissions.all()), [self.view_customer])

    def test_03_should_keep_built_in_role_when_delete_is_posted(self):
        """With a message."""
        role = Group.objects.get(name="ADMIN")

        response = self.client.post(reverse("roles_delete", args=[role.pk]), follow=True)

        self.assertContains(response, "cannot be deleted")
        self.assertTrue(Group.objects.filter(pk=role.pk).exists())

    def test_04_should_delete_custom_role_when_posted(self):
        """A role of one's own."""
        role = Group.objects.create(name="TEMP")

        self.client.post(reverse("roles_delete", args=[role.pk]))

        self.assertFalse(Group.objects.filter(pk=role.pk).exists())

    def test_05_should_not_grant_more_when_editor_lacks_a_permission(self):
        """No escalation, and unseen permissions are kept."""
        editor = make_user("editor", "editor@test.local", ["auth.change_group", "customers.view_customer"])
        role = Group.objects.create(name="OPS")
        kept = permission("orders.view_order")
        role.permissions.add(kept)
        self.client.force_login(editor)
        url = reverse("roles_edit", args=[role.pk])

        self.client.post(url, {"name": "OPS", "permissions": [permission("orders.delete_order").pk]})
        self.assertEqual(list(role.permissions.all()), [kept])

        self.client.post(url, {"name": "OPS", "permissions": [self.view_customer.pk]})
        self.assertEqual(set(role.permissions.all()), {kept, self.view_customer})
