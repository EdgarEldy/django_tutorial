"""Confirm an order.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.auth.decorators import permission_required
from django.utils.translation import gettext_lazy as _
from django.views.decorators.http import require_POST

from apps.orders import services
from apps.orders.views.change_status import _change_status


@require_POST
@permission_required("orders.confirm_order", raise_exception=True)
def confirm(request, pk):
    """Confirm an order."""
    return _change_status(request, pk, services.confirm_order, _("The order has been confirmed."))
