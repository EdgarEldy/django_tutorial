"""Configuration of the catalog application.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.apps import AppConfig


class CatalogConfig(AppConfig):
    """Registers the application under the `catalog` label.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    name = "apps.catalog"

    def ready(self):
        """Connect the signal receivers once the models are loaded."""
        from apps.catalog import signals  # noqa: F401
