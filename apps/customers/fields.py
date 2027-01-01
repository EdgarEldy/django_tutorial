"""Model field for telephone numbers.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.db import models

from apps.customers.validators import validate_telephone


class TelephoneField(models.CharField):
    """A CharField that validates telephone numbers and collapses their spaces.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    default_validators = [validate_telephone]

    def __init__(self, *args, **kwargs):
        """Fifty characters unless told otherwise."""
        kwargs.setdefault("max_length", 50)
        super().__init__(*args, **kwargs)

    def to_python(self, value):
        """Store a single space between groups."""
        value = super().to_python(value)
        return " ".join(value.split()) if value else value
