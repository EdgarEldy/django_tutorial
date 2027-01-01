"""Password complexity.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.test import TestCase

from apps.accounts.tests.constants import PASSWORD


class ValidatorTests(TestCase):
    """Password complexity.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def test_01_should_accept_when_password_mixes_characters(self):
        """Letter, digit and symbol."""
        validate_password(PASSWORD)

    def test_02_should_refuse_when_symbol_is_missing(self):
        """Two kinds out of three are not enough."""
        with self.assertRaises(ValidationError):
            validate_password("Str0ngpassw0rd")
