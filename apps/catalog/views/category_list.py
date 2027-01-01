"""Public list with search and pagination.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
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

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    model = Category
    paginate_by = 10
    context_object_name = "categories"

    def get_queryset(self):
        """Apply the search term of the query string."""
        return super().get_queryset().search(self.request.GET.get("search", ""))

    def get_context_data(self, **kwargs):
        """Keep the term in the search field."""
        return super().get_context_data(search=self.request.GET.get("search", "").strip(), **kwargs)
