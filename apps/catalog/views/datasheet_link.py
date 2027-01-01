"""Give a temporary public link to a datasheet.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.auth.mixins import PermissionRequiredMixin
from django.http import Http404
from django.urls import reverse
from django.utils.translation import gettext_lazy as _
from django.views.generic import DetailView

from apps.catalog.datasheet_token import datasheet_token
from apps.catalog.models import Product
from apps.core.mixins import ModalMixin


class DatasheetLinkView(PermissionRequiredMixin, ModalMixin, DetailView):
    """Give a temporary public link to a datasheet.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    permission_required = "catalog.change_product"
    model = Product
    fragment_template_name = "catalog/datasheet_link_fragment.html"
    page_template_name = "catalog/datasheet_link.html"

    def get_context_data(self, **kwargs):
        """Sign the link when it is asked for."""
        if not self.object.datasheet:
            raise Http404("No datasheet.")
        path = reverse("products_shared_datasheet", args=[datasheet_token(self.object)])
        return super().get_context_data(
            link=self.request.build_absolute_uri(path),
            modal_title=_("Temporary link"),
            cancel_url=self.object.get_absolute_url(),
            **kwargs,
        )
