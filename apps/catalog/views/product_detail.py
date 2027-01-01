"""Public page of a product, answering 304 when nothing changed.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.auth.decorators import login_not_required
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_control
from django.views.decorators.http import condition
from django.views.generic import DetailView

from apps.catalog.views.product_etag import _product_etag
from apps.catalog.views.product_last_modified import _product_last_modified
from apps.catalog.views.visible_product import _visible_product


@method_decorator(
    [
        login_not_required,
        cache_control(private=True, no_cache=True),
        condition(etag_func=_product_etag, last_modified_func=_product_last_modified),
    ],
    name="dispatch",
)
class ProductDetailView(DetailView):
    """Public page of a product, answering 304 when nothing changed.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    template_name = "catalog/product_detail.html"
    context_object_name = "product"

    def get_object(self, queryset=None):
        """Reuse the object read by the conditional request checks."""
        return _visible_product(self.request, self.kwargs["pk"])
