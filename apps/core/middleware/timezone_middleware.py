"""Show dates in the time zone of the browser, sent in the `timezone` cookie.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
import zoneinfo
from urllib.parse import unquote

from django.utils import timezone


class TimezoneMiddleware:
    """Show dates in the time zone of the browser, sent in the `timezone` cookie.

    Dates stay stored in UTC. An unknown name is ignored.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def __init__(self, get_response):
        """Keep the next step of the chain."""
        self.get_response = get_response

    def __call__(self, request):
        """Activate the zone for the duration of the request."""
        name = unquote(request.COOKIES.get("timezone", ""))
        try:
            timezone.activate(zoneinfo.ZoneInfo(name)) if name else timezone.deactivate()
        except (zoneinfo.ZoneInfoNotFoundError, ValueError, OSError):
            timezone.deactivate()
        return self.get_response(request)
