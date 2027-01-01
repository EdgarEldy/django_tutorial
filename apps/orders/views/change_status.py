"""Common part of the confirm and cancel actions.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib import messages
from django.core.exceptions import PermissionDenied, ValidationError
from django.shortcuts import get_object_or_404, redirect

from apps.orders.models import Order


def _change_status(request, pk, service, success):
    """Common part of the confirm and cancel actions."""
    if not request.user.is_staff:
        raise PermissionDenied
    order = get_object_or_404(Order, pk=pk)
    try:
        service(order.pk, request.user)
    except ValidationError as error:
        messages.error(request, " ".join(error.messages))
    else:
        messages.success(request, success)
    return redirect(order)
