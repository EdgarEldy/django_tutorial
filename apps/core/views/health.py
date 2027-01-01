"""Answer only when the application and its database work.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.auth.decorators import login_not_required
from django.db import connection
from django.http import HttpResponse
from django.views.decorators.http import require_GET


@login_not_required
@require_GET
def health(request):
    """Answer only when the application and its database work."""
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1")
    return HttpResponse("ok", content_type="text/plain")
