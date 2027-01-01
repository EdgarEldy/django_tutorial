"""Send the activation link, in text and HTML.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode

from apps.accounts.tokens import activation_token


def send_activation_email(request, user):
    """Send the activation link, in text and HTML."""
    path = reverse("activate", args=[urlsafe_base64_encode(force_bytes(user.pk)), activation_token.make_token(user)])
    context = {"user": user, "link": request.build_absolute_uri(path)}
    subject = render_to_string("accounts/activation_subject.txt", context).strip()
    message = EmailMultiAlternatives(subject, render_to_string("accounts/activation_email.txt", context), to=[user.email])
    message.attach_alternative(render_to_string("accounts/activation_email.html", context), "text/html")
    message.send()
