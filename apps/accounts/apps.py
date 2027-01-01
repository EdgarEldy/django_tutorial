"""Configuration of the accounts application.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.apps import AppConfig


class AccountsConfig(AppConfig):
    """Registers the application under the `accounts` label.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """
    name = "apps.accounts"

    def ready(self):
        """Connect the signal receivers once the models are loaded."""
        from apps.accounts import checks, signals  # noqa: F401
