"""Password rules added to Django's own.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.core.exceptions import ValidationError
from django.utils.translation import gettext as _


class ComplexityValidator:
    """Require a letter, a digit and a symbol.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def validate(self, password, user=None):
        """Raise when one of the three kinds of character is missing."""
        if not (
            any(c.isalpha() for c in password)
            and any(c.isdigit() for c in password)
            and any(not c.isalnum() for c in password)
        ):
            raise ValidationError(self.get_help_text(), code="password_not_complex")

    def get_help_text(self):
        """Sentence shown under the password field."""
        return _("The password needs at least one letter, one digit and one symbol.")
