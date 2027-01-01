"""Menu and columns of the role and permission screens.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import User


class RoleScreenTests(TestCase):
    """What an administrator and a user see of the roles.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def sign_in(self, role):
        """Sign in a new account holding the role."""
        user = User.objects.create_user(role.lower(), f"{role.lower()}@test.local")
        user.groups.add(Group.objects.get(name=role))
        self.client.force_login(user)

    def test_01_should_show_admin_section_when_user_manages_roles(self):
        """Roles and permissions have their own section, and the role is named."""
        self.sign_in("ADMIN")

        response = self.client.get(reverse("home"))

        self.assertContains(response, reverse("permissions_index"))
        self.assertContains(response, '<span class="user-trigger-role">ADMIN</span>')

    def test_02_should_hide_admin_section_when_user_has_no_right(self):
        """A plain user has no administration."""
        self.sign_in("USER")

        self.assertNotContains(self.client.get(reverse("home")), reverse("permissions_index"))

    def test_03_should_name_permissions_when_roles_are_listed(self):
        """The first codenames, then how many others."""
        self.sign_in("ADMIN")

        response = self.client.get(reverse("roles_index"))

        self.assertContains(response, "<code>view_category</code>, <code>view_product</code>")
        self.assertRegex(response.content.decode(), r"</code> \+\d+</td>")

    def test_04_should_split_resource_and_action_when_permissions_are_listed(self):
        """One column each."""
        self.sign_in("ADMIN")

        response = self.client.get(reverse("permissions_index"))

        self.assertContains(response, "<td>Order</td><td>confirm</td>")
