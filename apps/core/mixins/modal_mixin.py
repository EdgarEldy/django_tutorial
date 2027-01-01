"""Serve a view either inside the modal or as a full page.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.http import HttpResponse, HttpResponseRedirect


class ModalMixin:
    """Serve a view either inside the modal or as a full page.

    A request carrying the `X-Modal` header receives an HTML fragment. After a
    success it receives 204 with `X-Redirect`, and the script loads that page.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    fragment_template_name = "partials/form_fragment.html"
    page_template_name = "partials/form_page.html"
    success_message = ""

    @property
    def is_modal(self):
        """Tell whether the request comes from the modal."""
        return self.request.headers.get("X-Modal") == "1"

    def get_template_names(self):
        """Fragment for the modal, page otherwise."""
        return [self.fragment_template_name if self.is_modal else self.page_template_name]

    def done(self, url):
        """Answer a successful POST in the way the caller expects."""
        if self.is_modal:
            return HttpResponse(status=204, headers={"X-Redirect": str(url)})
        return HttpResponseRedirect(url)
