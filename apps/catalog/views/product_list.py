"""Public list with filters, ordering and pagination.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.auth.decorators import login_not_required
from django.utils.decorators import method_decorator
from django.views.generic import ListView

from apps.catalog import caching
from apps.catalog.forms import ProductFilterForm
from apps.catalog.models import Product


@method_decorator(login_not_required, name="dispatch")
class ProductListView(ListView):
    """Public list with filters, ordering and pagination.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    paginate_by = 10
    context_object_name = "products"
    template_name = "catalog/product_list.html"

    def get_queryset(self):
        """Apply the filters that are valid; invalid ones are reported."""
        self.filter_form = ProductFilterForm(self.request.GET)
        self.filter_form.is_valid()
        criteria = getattr(self.filter_form, "cleaned_data", {})
        return Product.objects.visible_to(self.request.user).select_related("category").filtered(**criteria)

    def get_context_data(self, **kwargs):
        """Add the filter form and the cached figures."""
        return super().get_context_data(
            filter_form=self.filter_form, statistics=caching.active_statistics(), **kwargs
        )
