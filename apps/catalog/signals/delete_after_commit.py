"""A rolled back transaction must keep its file.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.db import transaction


def _delete_after_commit(file):
    """A rolled back transaction must keep its file."""
    storage, name = file.storage, file.name
    transaction.on_commit(lambda: storage.delete(name))
