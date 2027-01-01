"""Reusable queries of the catalogue.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.db import models


class CategoryQuerySet(models.QuerySet):
    """Queries on categories.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def search(self, term):
        """Categories whose name contains the term; all of them when it is empty."""
        term = term.strip()
        return self.filter(category_name__icontains=term) if term else self
