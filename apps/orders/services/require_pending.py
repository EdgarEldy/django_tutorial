"""A confirmed order is cancelled, never changed or erased.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _


def _require_pending(order):
    """A confirmed order is cancelled, never changed or erased."""
    if not order.is_pending:
        raise ValidationError(_("Only a pending order can be changed or deleted."), code="not_pending")
