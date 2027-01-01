"""Back office of the customers.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib import admin

from apps.customers.models import Customer


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    """List and search customers.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    list_display = ["last_name", "first_name", "email", "telephone", "created_at"]
    search_fields = ["first_name", "last_name", "email"]
    date_hierarchy = "created_at"
