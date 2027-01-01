"""Queries on customers.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.db import models


class CustomerQuerySet(models.QuerySet):
    """Search and reports.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def search(self, term):
        """Customers matching every word in a first name, last name or email."""
        queryset = self
        for word in term.replace("\x00", "").split():
            queryset = queryset.filter(
                models.Q(first_name__icontains=word)
                | models.Q(last_name__icontains=word)
                | models.Q(email__icontains=word)
            )
        return queryset

    def of_email_domain(self, domain):
        """Customers of one email domain, written with the ORM."""
        return self.filter(email__iendswith=f"@{domain}").order_by("email")

    def of_email_domain_raw(self, domain):
        """The same report in SQL. The value travels as a parameter, never in the text."""
        table = self.model._meta.db_table
        return self.raw(
            f"SELECT * FROM {table} WHERE split_part(lower(email), '@', 2) = lower(%s) ORDER BY email",
            [domain],
        )
