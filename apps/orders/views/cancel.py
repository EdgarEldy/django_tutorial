"""Cancel an order.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.utils.translation import gettext_lazy as _
from django.views.decorators.http import require_POST

from apps.orders import services
from apps.orders.views.change_status import _change_status


@require_POST
def cancel(request, pk):
    """Cancel an order."""
    return _change_status(request, pk, services.cancel_order, _("The order has been cancelled."))
