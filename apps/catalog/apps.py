"""Configuration of the catalog application.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.apps import AppConfig


class CatalogConfig(AppConfig):
    """Registers the application under the `catalog` label.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    name = "apps.catalog"

    def ready(self):
        """Connect the signal receivers once the models are loaded."""
        from apps.catalog import signals  # noqa: F401
