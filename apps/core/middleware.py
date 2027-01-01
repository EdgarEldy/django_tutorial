"""Middleware shared by every request.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
import logging
import time

logger = logging.getLogger("core.requests")


class RequestLoggingMiddleware:
    """Log method, path, status and duration of each request.

    Bodies, query strings and headers are left out: they can carry secrets.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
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
        logger.info(
            "%s %s -> %s in %.1f ms",
            request.method,
            request.path,
            response.status_code,
            elapsed_ms,
        )
        return response
