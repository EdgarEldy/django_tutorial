"""Configuration of the orders application.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.apps import AppConfig
from django.utils.translation import gettext_lazy as _


class OrdersConfig(AppConfig):
    """Registers the application under the `orders` label.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    name = "apps.orders"
    verbose_name = _("orders")

    def ready(self):
        """Connect the signal receivers once the models are loaded."""
        from apps.orders import signals  # noqa: F401
