"""Public list with search and pagination.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.auth.decorators import login_not_required
from django.utils.decorators import method_decorator
from django.views.generic import ListView

from apps.catalog.models import Category


@method_decorator(login_not_required, name="dispatch")
class CategoryListView(ListView):
    """Public list with search and pagination.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    model = Category
    paginate_by = 10
    context_object_name = "categories"

    def get_queryset(self):
        """Apply the search term and count the products of each row."""
        queryset = super().get_queryset().search(self.request.GET.get("search", ""))
        only_active = not self.request.user.has_perm("catalog.change_product")
        return queryset.with_product_count(only_active).order_by("category_name")

    def get_context_data(self, **kwargs):
        """Keep the term in the search field."""
        return super().get_context_data(search=self.request.GET.get("search", "").strip(), **kwargs)
