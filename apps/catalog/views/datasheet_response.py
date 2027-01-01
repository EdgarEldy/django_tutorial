"""Send the datasheet of a product as a download.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.http import FileResponse, Http404


def datasheet_response(product):
    """The file as an attachment, or 404 when there is none."""
    if not product.datasheet:
        raise Http404("No datasheet.")
    try:
        file = product.datasheet.open("rb")
    except FileNotFoundError as error:
        raise Http404("No datasheet.") from error
    return FileResponse(file, as_attachment=True, filename=f"datasheet-{product.pk}.pdf")
