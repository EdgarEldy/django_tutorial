"""Like the tag, withheld while a message is waiting to be shown.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.messages import get_messages

from apps.catalog.views.product_modified import _product_modified


def _product_last_modified(request, pk):
    """Like the tag, withheld while a message is waiting to be shown."""
    return None if len(get_messages(request)) else _product_modified(request, pk)
