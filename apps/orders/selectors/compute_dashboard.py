"""Counts, revenue of the confirmed orders and the last six months of it.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from decimal import Decimal

from django.db.models import Count, Sum
from django.db.models.functions import TruncMonth

from apps.catalog.models import Product
from apps.customers.models import Customer
from apps.orders.models import Order


def _compute_dashboard():
    """Counts, revenue of the confirmed orders and the last six months of it."""
    confirmed = Order.objects.filter(status=Order.Status.CONFIRMED)
    monthly = (
        confirmed.annotate(month=TruncMonth("created_at"))
        .values("month")
        .annotate(orders=Count("pk"), revenue=Sum("total_amount"))
        .order_by("-month")[:6]
    )
    return {
        "customers": Customer.objects.count(),
        "products": Product.objects.filter(active=True).count(),
        "pending": Order.objects.filter(status=Order.Status.PENDING).count(),
        "revenue": confirmed.aggregate(total=Sum("total_amount"))["total"] or Decimal("0"),
        "monthly": list(monthly),
    }
