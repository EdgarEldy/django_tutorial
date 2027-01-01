"""Sales per status, in an asynchronous view.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from asgiref.sync import sync_to_async

from django.core.exceptions import PermissionDenied
from django.shortcuts import render
from django.views.decorators.http import require_GET

from apps.orders import selectors


@require_GET
async def summary(request):
    """Sales per status, in an asynchronous view."""
    user = await request.auser()
    if not user.is_staff:
        raise PermissionDenied
    context = await selectors.sales_summary()
    # Template context processors are synchronous.
    return await sync_to_async(render)(request, "orders/summary.html", context)
