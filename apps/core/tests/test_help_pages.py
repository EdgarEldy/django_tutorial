"""Flatpages and redirects.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.test import TestCase


class HelpPageTests(TestCase):
    """Flatpages and redirects.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def test_01_should_show_page_when_anonymous(self):
        """Public."""
        self.assertContains(self.client.get("/help/getting-started/"), "Getting started")

    def test_02_should_redirect_when_old_path_is_requested(self):
        """From the redirects table."""
        response = self.client.get("/help/")

        self.assertRedirects(response, "/help/getting-started/", status_code=301)

    def test_03_should_answer_404_when_page_is_unknown(self):
        """No flatpage, no redirect."""
        self.assertEqual(self.client.get("/help/nothing/").status_code, 404)
