"""Download the datasheet of a product the visitor may see.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.auth.decorators import login_not_required
from django.http import FileResponse, Http404
from django.views.decorators.http import require_GET

from apps.catalog.views.visible_product import _visible_product


@login_not_required
@require_GET
def product_datasheet(request, pk):
    """Download the datasheet of a product the visitor may see."""
    product = _visible_product(request, pk)
    if not product.datasheet:
        raise Http404("No datasheet.")
    try:
        file = product.datasheet.open("rb")
    except FileNotFoundError as error:
        raise Http404("No datasheet.") from error
    return FileResponse(file, as_attachment=True, filename=f"datasheet-{product.pk}.pdf")
