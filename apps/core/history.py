"""Write the history of changes of any object.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from apps.core.models import HistoryEntry


def record(instance, action, author=None):
    """Add an entry to the history of an object."""
    return HistoryEntry.objects.create(content_object=instance, action=action, author=author)
