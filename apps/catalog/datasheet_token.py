"""Signed and expiring token of a datasheet, with `django.core.signing`.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.core import signing

DATASHEET_SALT = "catalog.datasheet"
DATASHEET_LINK_AGE = 24 * 60 * 60


def datasheet_token(product):
    """Token naming the product; `signing.loads` refuses it once altered or old."""
    return signing.dumps(product.pk, salt=DATASHEET_SALT)
