"""Admin pages of the user accounts.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from apps.accounts.models import User


@admin.register(User)
class AccountAdmin(UserAdmin):
    """Django's user admin, extended with the account lock.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """
    list_display = ["username", "email", "is_active", "account_locked", "is_staff"]
    fieldsets = UserAdmin.fieldsets + (("Security", {"fields": ["account_locked"]}),)
    add_fieldsets = (
        (None, {"classes": ["wide"], "fields": ["username", "email", "password1", "password2"]}),
    )
