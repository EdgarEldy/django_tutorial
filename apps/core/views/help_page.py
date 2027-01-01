"""Public help pages, edited in the admin as flatpages.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.auth.decorators import login_not_required
from django.contrib.flatpages.views import flatpage


@login_not_required
def help_page(request, page):
    """The flatpage stored under /help/."""
    return flatpage(request, url=f"/help/{page}/")
