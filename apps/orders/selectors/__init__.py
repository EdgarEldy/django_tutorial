"""Read-only figures computed over the orders.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from apps.orders.selectors.dashboard_figures import DASHBOARD_KEY, DASHBOARD_TIMEOUT, dashboard_figures
from apps.orders.selectors.visible_orders import visible_orders
from apps.orders.selectors.sales_summary import sales_summary

__all__ = [
    "DASHBOARD_KEY",
    "DASHBOARD_TIMEOUT",
    "visible_orders",
    "dashboard_figures",
    "sales_summary",
]
