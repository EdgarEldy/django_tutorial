"""Name the inactive products, so that the user knows which lines to remove.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _


def _refuse_inactive(products):
    """Name the inactive products, so that the user knows which lines to remove."""
    names = ", ".join(sorted(product.product_name for product in products if not product.active))
    if names:
        raise ValidationError(
            _("An inactive product cannot be ordered: %(names)s."),
            code="inactive_product",
            params={"names": names},
        )
