"""Download the datasheet of a product the visitor may see.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.auth.decorators import login_not_required
from django.views.decorators.http import require_GET

from apps.catalog.views.datasheet_response import datasheet_response
from apps.catalog.views.visible_product import _visible_product


@login_not_required
@require_GET
def product_datasheet(request, pk):
    """Download the datasheet of a product the visitor may see."""
    return datasheet_response(_visible_product(request, pk))
