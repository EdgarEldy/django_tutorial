"""Download a datasheet from a signed link, without an account.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.auth.decorators import login_not_required
from django.core import signing
from django.http import Http404
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_GET

from apps.catalog.datasheet_token import DATASHEET_LINK_AGE, DATASHEET_SALT
from apps.catalog.models import Product
from apps.catalog.views.datasheet_response import datasheet_response


@login_not_required
@require_GET
def shared_datasheet(request, token):
    """The link works for a day, even for a withdrawn product."""
    try:
        pk = signing.loads(token, salt=DATASHEET_SALT, max_age=DATASHEET_LINK_AGE)
    except signing.BadSignature as error:
        raise Http404("This link is invalid or has expired.") from error
    return datasheet_response(get_object_or_404(Product, pk=pk))
