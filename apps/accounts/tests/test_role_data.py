"""What the migration and the registration set up.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.auth.models import Group
from django.core.checks import Tags, run_checks
from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import User


class RoleDataTests(TestCase):
    """What the migration and the registration set up.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def test_01_should_exist_when_database_is_migrated(self):
        """ADMIN manages everything, USER reads the catalogue."""
        user_role = Group.objects.get(name="USER")

        self.assertEqual(
            sorted(user_role.permissions.values_list("codename", flat=True)), ["view_category", "view_product"]
        )
        self.assertTrue(Group.objects.get(name="ADMIN").permissions.filter(codename="confirm_order").exists())

    def test_02_should_give_user_role_when_account_registers(self):
        """Sign-up."""
        password = "Str0ng-pass-word!"
        self.client.post(
            reverse("register"),
            {
                "first_name": "Carol", "last_name": "Petit", "username": "carol",
                "email": "carol@test.local", "password1": password, "password2": password,
            },
        )

        self.assertEqual([g.name for g in User.objects.get(username="carol").groups.all()], ["USER"])

    def test_03_should_warn_when_a_built_in_role_is_missing(self):
        """System check."""
        self.assertEqual([e for e in run_checks(tags=[Tags.database], databases=["default"]) if e.id == "accounts.W001"], [])
        Group.objects.filter(name="USER").delete()

        found = [e for e in run_checks(tags=[Tags.database], databases=["default"]) if e.id == "accounts.W001"]

        self.assertEqual(len(found), 1)
