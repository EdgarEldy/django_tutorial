"""Read-only figures computed over the orders.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from decimal import Decimal

from django.core.cache import cache
from django.db.models import Count, Sum
from django.db.models.functions import TruncMonth

from apps.catalog.models import Product
from apps.customers.models import Customer
from apps.orders.models import Order

DASHBOARD_KEY = "orders:dashboard"
DASHBOARD_TIMEOUT = 5 * 60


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


def dashboard_figures():
    """The figures of the dashboard, from the cache when possible."""
    return cache.get_or_set(DASHBOARD_KEY, _compute_dashboard, DASHBOARD_TIMEOUT)


async def sales_summary():
    """Orders and amounts per status, read with the asynchronous ORM."""
    rows = Order.objects.values("status").annotate(orders=Count("pk"), amount=Sum("total_amount")).order_by("status")
    by_status = [{**row, "label": Order.Status(row["status"]).label} async for row in rows]
    totals = await Order.objects.filter(status=Order.Status.CONFIRMED).aaggregate(revenue=Sum("total_amount"))
    return {"by_status": by_status, "revenue": totals["revenue"] or Decimal("0")}
