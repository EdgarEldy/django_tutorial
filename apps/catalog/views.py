"""Pages of the categories.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
import csv

from django.contrib.auth.decorators import login_not_required
from django.core.exceptions import PermissionDenied
from django.http import StreamingHttpResponse
from django.urls import reverse_lazy
from django.utils.decorators import method_decorator
from django.views.decorators.http import require_GET
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from apps.catalog.forms import CategoryForm
from apps.catalog.models import Category
from apps.core.mixins import ModalDeleteMixin, ModalFormMixin, StaffRequiredMixin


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


class CategoryCreateView(StaffRequiredMixin, ModalFormMixin, CreateView):
    """Creation form.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    model = Category
    form_class = CategoryForm
    success_url = reverse_lazy("categories_index")
    modal_title = "Create category"
    submit_label = "Create"
    success_message = "The category has been created."


class CategoryUpdateView(StaffRequiredMixin, ModalFormMixin, UpdateView):
    """Edit form.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    model = Category
    form_class = CategoryForm
    success_url = reverse_lazy("categories_index")
    modal_title = "Edit category"
    submit_label = "Save changes"
    success_message = "The category has been updated."


class CategoryDeleteView(StaffRequiredMixin, ModalDeleteMixin, DeleteView):
    """Confirmation, then deletion by POST.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    model = Category
    success_url = reverse_lazy("categories_index")
    modal_title = "Delete category"
    success_message = "The category has been deleted."
    protected_message = "This category still has products and cannot be deleted."


class Echo:
    """A file-like object that returns each line instead of storing it.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def write(self, value):
        """Hand the line back to the caller."""
        return value


def _safe_cell(value):
    """Stop a spreadsheet from reading a value as a formula."""
    return f"'{value}" if value[:1] in ("=", "+", "-", "@", "\t", "\r") else value


@require_GET
def export_categories(request):
    """Stream every category as CSV, for administrators."""
    if not request.user.is_staff:
        raise PermissionDenied
    writer = csv.writer(Echo())

    def rows():
        """Produce the header, then one line per category."""
        yield writer.writerow(["id", "category_name"])
        for category in Category.objects.iterator():
            yield writer.writerow([category.pk, _safe_cell(category.category_name)])

    return StreamingHttpResponse(
        rows(),
        content_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="categories.csv"'},
    )
