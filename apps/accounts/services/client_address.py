"""Address of the client.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.conf import settings


def client_address(request):
    """Address of the client.

    `X-Forwarded-For` is only read behind the proxies declared in
    TRUSTED_PROXY_COUNT, counting from its end: the rest can be forged.
    """
    if request is None:
        return ""
    forwarded = [item.strip() for item in request.META.get("HTTP_X_FORWARDED_FOR", "").split(",") if item.strip()]
    count = settings.TRUSTED_PROXY_COUNT
    if count and len(forwarded) >= count:
        return forwarded[-count]
    return request.META.get("REMOTE_ADDR", "")
