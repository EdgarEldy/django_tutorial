"""The page also depends on the visitor; a pending message forbids a 304.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
import hashlib

from django.contrib.messages import get_messages
from django.utils.translation import get_language

from apps.catalog.views.product_modified import _product_modified


def _product_etag(request, pk):
    """The page also depends on the visitor; a pending message forbids a 304."""
    if len(get_messages(request)):
        return None
    parts = [
        str(pk),
        _product_modified(request, pk).isoformat(),
        str(request.user.pk),
        str(request.user.has_perm("catalog.change_product")),
        get_language(),
        request.COOKIES.get("csrftoken", ""),
    ]
    return '"' + hashlib.sha256("|".join(parts).encode()).hexdigest() + '"'
