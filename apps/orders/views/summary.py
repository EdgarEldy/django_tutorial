"""Sales per status, in an asynchronous view.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from asgiref.sync import sync_to_async

from django.contrib.auth.decorators import permission_required
from django.shortcuts import render
from django.views.decorators.http import require_GET

from apps.orders import selectors


@require_GET
@permission_required("orders.view_order", raise_exception=True)
async def summary(request):
    """Sales per status, in an asynchronous view."""
    context = await selectors.sales_summary()
    # Template context processors are synchronous.
    return await sync_to_async(render)(request, "orders/summary.html", context)
