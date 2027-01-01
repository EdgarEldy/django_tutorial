"""Stream every category as CSV, for administrators.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
import csv

from django.core.exceptions import PermissionDenied
from django.http import StreamingHttpResponse
from django.views.decorators.http import require_GET

from apps.catalog.models import Category
from apps.catalog.views.echo import Echo
from apps.catalog.views.safe_cell import _safe_cell


@require_GET
def export_categories(request):
    """Stream every category as CSV, for administrators."""
    if not request.user.is_staff:
        raise PermissionDenied
    writer = csv.writer(Echo())

    def rows():
        """Produce the header, then one line per category."""
        yield writer.writerow(["id", "category_name"])
        for category in Category.objects.iterator():
            yield writer.writerow([category.pk, _safe_cell(category.category_name)])

    return StreamingHttpResponse(
        rows(),
        content_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="categories.csv"'},
    )
