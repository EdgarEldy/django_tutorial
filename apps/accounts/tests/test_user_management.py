"""Roles, lock and deletion.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import User
from apps.accounts.tests.factories import make_admin, make_user


class UserManagementTests(TestCase):
    """Roles, lock and deletion.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def setUp(self):
        """An administrator and another account."""
        self.admin = make_admin()
        self.account = make_user()
        self.client.force_login(self.admin)
        self.edit = reverse("users_edit", args=[self.account.pk])

    def data(self, **changes):
        """Form data keeping the identity of the account."""
        return {"username": self.account.username, "email": self.account.email, **changes}

    def roles(self, account):
        """Role names of an account."""
        account.refresh_from_db()
        return sorted(account.groups.values_list("name", flat=True))

    def test_01_should_assign_roles_when_data_is_valid(self):
        """From the modal."""
        ids = list(Group.objects.values_list("pk", flat=True))

        response = self.client.post(self.edit, self.data(roles=ids), HTTP_X_MODAL="1")

        self.assertEqual(response.status_code, 204)
        self.assertEqual(self.roles(self.account), ["ADMIN", "USER"])

    def test_02_should_lock_and_unlock_when_box_changes(self):
        """The lock follows the box."""
        self.client.post(self.edit, self.data(account_locked="on"))
        self.account.refresh_from_db()
        self.assertTrue(self.account.account_locked)

        self.client.post(self.edit, self.data())
        self.account.refresh_from_db()
        self.assertFalse(self.account.account_locked)

    def test_03_should_delete_when_posted(self):
        """Another account."""
        self.client.post(reverse("users_delete", args=[self.account.pk]))

        self.assertFalse(User.objects.filter(pk=self.account.pk).exists())

    def test_04_should_keep_role_when_editor_lacks_its_permissions(self):
        """An editor cannot create an administrator."""
        editor = make_user("editor", "editor@test.local", ["accounts.change_user"])
        self.client.force_login(editor)

        self.client.post(self.edit, self.data(roles=[Group.objects.get(name="ADMIN").pk]))

        self.assertNotIn("ADMIN", self.roles(self.account))

    def test_05_should_hide_superuser_when_editor_is_not_superuser(self):
        """Left to superusers."""
        root = User.objects.create_superuser("root", "root@test.local", "x")

        self.assertEqual(self.client.get(reverse("users_edit", args=[root.pk])).status_code, 404)
        self.assertNotContains(self.client.get(reverse("users_index")), "root@test.local")

    def test_06_should_filter_when_searched(self):
        """By username or email."""
        response = self.client.get(reverse("users_index"), {"search": "BOB"})

        self.assertEqual([a.username for a in response.context["accounts"]], ["bob"])

    def test_07_should_rename_account_when_data_is_valid(self):
        """The email is stored in lower case."""
        self.client.post(self.edit, self.data(username="robert", email="Robert@Test.local"))
        self.account.refresh_from_db()

        self.assertEqual((self.account.username, self.account.email), ("robert", "robert@test.local"))

    def test_08_should_keep_identity_when_editor_lacks_a_role_of_the_account(self):
        """Changing the email would give the account away."""
        self.account.groups.add(Group.objects.get(name="ADMIN"))
        self.client.force_login(make_user("editor", "editor@test.local", ["accounts.change_user"]))

        self.client.post(self.edit, {"username": "stolen", "email": "stolen@test.local"})
        self.account.refresh_from_db()

        self.assertEqual((self.account.username, self.account.email), ("bob", "bob@test.local"))

    def test_09_should_lock_and_unlock_when_posted_from_the_list(self):
        """One action each."""
        self.client.post(reverse("users_lock", args=[self.account.pk]))
        self.account.refresh_from_db()
        self.assertTrue(self.account.account_locked)

        self.client.post(reverse("users_unlock", args=[self.account.pk]))
        self.account.refresh_from_db()
        self.assertFalse(self.account.account_locked)

    def test_10_should_not_lock_when_account_is_own_or_method_is_get(self):
        """Nobody locks themselves out, and a link changes nothing."""
        self.client.post(reverse("users_lock", args=[self.admin.pk]))
        self.admin.refresh_from_db()
        self.assertFalse(self.admin.account_locked)

        self.assertEqual(self.client.get(reverse("users_lock", args=[self.account.pk])).status_code, 405)

    def test_11_should_not_offer_at_sign_when_user_is_edited(self):
        """The help text matches what the username accepts."""
        response = self.client.get(self.edit)

        self.assertContains(response, "Letters, digits and ./+/-/_ only.")
