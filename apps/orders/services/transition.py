"""Apply an allowed change of status.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

from apps.core.history import record
from apps.orders.services.lock import _lock


def _transition(order_id, target, action, author):
    """Apply an allowed change of status."""
    order = _lock(order_id)
    if not order.can_become(target):
        raise ValidationError(_("This change of status is not allowed."), code="bad_transition")
    order.status = target
    order.save(update_fields=["status", "updated_at"])
    record(order, action, author)
    return order
