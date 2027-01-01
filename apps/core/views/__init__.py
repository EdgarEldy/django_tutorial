"""Views that belong to no business domain.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from apps.core.views.health import health
from apps.core.views.help_page import help_page

__all__ = [
    "health",
    "help_page",
]
