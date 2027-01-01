"""Root URL configuration.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib import admin
from django.contrib.auth.decorators import login_not_required
from django.contrib.sitemaps.views import sitemap
from django.urls import include, path
from django.views.decorators.cache import cache_page
from django.views.i18n import set_language

from apps.catalog.feeds import NewProductsFeed
from apps.catalog.sitemaps import ProductSitemap
from apps.core.views import health, help_page
from apps.orders.views import DashboardView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("health/", health, name="health"),
    path("i18n/setlang/", login_not_required(set_language), name="set_language"),
    path("accounts/", include("apps.accounts.urls")),
    path("", include("apps.accounts.role_urls")),
    path("", include("apps.accounts.user_urls")),
    path("help/<slug:page>/", help_page, name="help_page"),
    path("categories/", include("apps.catalog.urls")),
    path("products/", include("apps.catalog.product_urls")),
    path("customers/", include("apps.customers.urls")),
    path("orders/", include("apps.orders.urls")),
    # Public documents, cached five minutes: they do not depend on the visitor.
    path("feed/products/", login_not_required(cache_page(300)(NewProductsFeed())), name="products_feed"),
    path(
        "sitemap.xml",
        login_not_required(cache_page(300)(sitemap)),
        {"sitemaps": {"products": ProductSitemap}},
        name="sitemap",
    ),
    path("", DashboardView.as_view(), name="home"),
]
