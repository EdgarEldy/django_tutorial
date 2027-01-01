"""Tests of the development administrator command.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from io import StringIO
from unittest.mock import patch

from django.core.management import CommandError, call_command
from django.test import TestCase, override_settings

from apps.accounts.models import User

ENVIRONMENT = {"ADMIN_EMAIL": "root@example.com", "ADMIN_PASSWORD": "Str0ng-pass-word!"}


@patch.dict("os.environ", ENVIRONMENT)
class CreateDevAdminTests(TestCase):
    """`create_dev_admin`.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    @override_settings(DEBUG=True)
    def test_01_should_create_one_administrator_when_run_twice(self):
        """The command can be replayed."""
        call_command("create_dev_admin", stdout=StringIO())
        call_command("create_dev_admin", stdout=StringIO())

        admin = User.objects.get(email="root@example.com")
        self.assertTrue(admin.is_superuser)
        self.assertTrue(admin.check_password(ENVIRONMENT["ADMIN_PASSWORD"]))

    @override_settings(DEBUG=False)
    def test_02_should_refuse_when_debug_is_off(self):
        """It never runs in production."""
        with self.assertRaises(CommandError):
            call_command("create_dev_admin")

        self.assertFalse(User.objects.exists())
