"""Common part of the confirm and cancel actions.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404, redirect

from apps.orders import selectors


def _change_status(request, pk, service, success):
    """Common part of the confirm and cancel actions."""
    order = get_object_or_404(selectors.visible_orders(request.user), pk=pk)
    try:
        service(order.pk, request.user)
    except ValidationError as error:
        messages.error(request, " ".join(error.messages))
    else:
        messages.success(request, success)
    return redirect(order)
