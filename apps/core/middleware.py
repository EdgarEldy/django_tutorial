"""Middleware shared by every request.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
import logging
import time
import zoneinfo
from urllib.parse import unquote

from django.utils import timezone

logger = logging.getLogger("core.requests")


class RequestLoggingMiddleware:
    """Log method, path, status and duration of each request.

    Bodies, query strings, headers and URL tokens are left out: they can carry secrets.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def __init__(self, get_response):
        """Keep the next step of the chain; Django calls this once, at start."""
        self.get_response = get_response

    def __call__(self, request):
        """Time the request, pass it on, then log the outcome."""
        started = time.perf_counter()
        response = self.get_response(request)
        elapsed_ms = (time.perf_counter() - started) * 1000
        match = request.resolver_match
        # A token in the URL is a secret: log the route pattern instead of the path.
        path = f"/{match.route}" if match and "token" in match.kwargs else request.path
        logger.info(
            "%s %s -> %s in %.1f ms",
            request.method,
            path,
            response.status_code,
            elapsed_ms,
        )
        return response


class TimezoneMiddleware:
    """Show dates in the time zone of the browser, sent in the `timezone` cookie.

    Dates stay stored in UTC. An unknown name is ignored.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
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
