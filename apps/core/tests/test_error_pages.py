"""Tests of the 403, 404 and 500 pages.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.auth.models import AnonymousUser
from django.core.exceptions import PermissionDenied
from django.test import RequestFactory, TestCase
from django.views import defaults


class ErrorPageTests(TestCase):
    """The error pages of the application replace the bare ones of Django.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def _request(self):
        """Build an anonymous request for a default error view."""
        request = RequestFactory().get("/")
        request.user = AnonymousUser()
        return request

    def test_01_should_render_layout_when_page_is_missing(self):
        """An unknown URL is answered inside the layout."""
        response = self.client.get("/no-such-page/")

        self.assertContains(response, "404 - Page not found", status_code=404)
        self.assertTemplateUsed(response, "base.html")

    def test_02_should_explain_refusal_when_permission_is_denied(self):
        """A refused user is told why and can go back."""
        response = defaults.permission_denied(self._request(), PermissionDenied())

        self.assertContains(response, "403 - Access denied", status_code=403)

    def test_03_should_render_without_context_when_server_fails(self):
        """The 500 page needs neither user nor database."""
        with self.assertNumQueries(0):
            response = defaults.server_error(self._request())

        self.assertContains(response, "500 - Server error", status_code=500)
