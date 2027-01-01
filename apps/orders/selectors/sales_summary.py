"""Orders and amounts per status, read with the asynchronous ORM.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from decimal import Decimal

from django.db.models import Count, Sum

from apps.orders.models import Order


async def sales_summary():
    """Orders and amounts per status, read with the asynchronous ORM."""
    rows = Order.objects.values("status").annotate(orders=Count("pk"), amount=Sum("total_amount")).order_by("status")
    by_status = [{**row, "label": Order.Status(row["status"]).label} async for row in rows]
    totals = await Order.objects.filter(status=Order.Status.CONFIRMED).aaggregate(revenue=Sum("total_amount"))
    return {"by_status": by_status, "revenue": totals["revenue"] or Decimal("0")}
