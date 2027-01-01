"""Root URL configuration.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib import admin
from django.urls import include, path
from django.views.generic import TemplateView

from apps.core.views import health

urlpatterns = [
    path("admin/", admin.site.urls),
    path("health/", health, name="health"),
    path("accounts/", include("apps.accounts.urls")),
    path("categories/", include("apps.catalog.urls")),
    path("", TemplateView.as_view(template_name="core/dashboard.html"), name="home"),
    path("", include("app.urls")),
]
