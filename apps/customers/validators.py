"""Reusable check of telephone numbers.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
import re

from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

# An optional +, then digits that may be grouped with spaces, dots, dashes or brackets.
TELEPHONE = re.compile(r"^\+?[0-9 ().-]+$")
MINIMUM_DIGITS = 6
MAXIMUM_DIGITS = 15


def validate_telephone(value):
    """Refuse a value that cannot be a telephone number."""
    digits = sum(character.isdigit() for character in value)
    if not TELEPHONE.match(value) or not MINIMUM_DIGITS <= digits <= MAXIMUM_DIGITS:
        raise ValidationError(
            _("Enter a telephone number of 6 to 15 digits, for example +257 79 123 456."),
            code="invalid_telephone",
        )
