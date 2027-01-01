"""Counts of the store and the confirmed orders of the last six months.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.db.models import Count, Sum
from django.db.models.functions import TruncMonth

from apps.catalog.models import Category, Product
from apps.customers.models import Customer
from apps.orders.models import Order


def _compute_dashboard():
    """Counts of the store and the confirmed orders of the last six months."""
    confirmed = Order.objects.filter(status=Order.Status.CONFIRMED)
    monthly = (
        confirmed.annotate(month=TruncMonth("created_at"))
        .values("month")
        .annotate(orders=Count("pk"), revenue=Sum("total_amount"))
        .order_by("-month")[:6]
    )
    return {
        "categories": Category.objects.count(),
        "customers": Customer.objects.count(),
        "products": Product.objects.filter(active=True).count(),
        "monthly": list(monthly),
    }
