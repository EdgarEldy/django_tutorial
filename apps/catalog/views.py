"""Pages of the categories and the products.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
import csv
import hashlib

from django.contrib.auth.decorators import login_not_required
from django.contrib.messages import get_messages
from django.core.exceptions import PermissionDenied
from django.db.models import Prefetch
from django.http import FileResponse, Http404, StreamingHttpResponse
from django.shortcuts import get_object_or_404
from django.urls import reverse_lazy
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_control
from django.views.decorators.http import condition, require_GET
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView
from django.utils.translation import get_language
from django.utils.translation import gettext_lazy as _

from apps.catalog import caching
from apps.catalog.forms import CategoryForm, ProductFilterForm, ProductForm
from apps.catalog.models import Category, Product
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
        """Apply the search term and count the products of each row."""
        queryset = super().get_queryset().search(self.request.GET.get("search", ""))
        only_active = not self.request.user.is_staff
        return queryset.with_product_count(only_active).order_by("category_name")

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
    modal_title = _("Create category")
    submit_label = _("Create")
    success_message = _("The category has been created.")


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
    modal_title = _("Edit category")
    submit_label = _("Save changes")
    success_message = _("The category has been updated.")


class CategoryDeleteView(StaffRequiredMixin, ModalDeleteMixin, DeleteView):
    """Confirmation, then deletion by POST.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    model = Category
    success_url = reverse_lazy("categories_index")
    modal_title = _("Delete category")
    success_message = _("The category has been deleted.")
    protected_message = _("This category still has products and cannot be deleted.")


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


@method_decorator(login_not_required, name="dispatch")
class CategoryDetailView(DetailView):
    """A category, its figures and its products ranked by price.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    context_object_name = "category"

    def get_queryset(self):
        """Fetch the products in one extra query."""
        products = Product.objects.visible_to(self.request.user).with_price_rank().order_by("price_rank", "pk")
        return (
            Category.objects.with_product_count(only_active=not self.request.user.is_staff)
            .with_top_product()
            .prefetch_related(Prefetch("products", queryset=products, to_attr="ranked_products"))
        )


@method_decorator(login_not_required, name="dispatch")
class ProductListView(ListView):
    """Public list with filters, ordering and pagination.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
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


def _visible_product(request, pk):
    """The product as this visitor may see it, loaded once per request."""
    if not hasattr(request, "_product"):
        products = Product.objects.visible_to(request.user).select_related("category")
        request._product = get_object_or_404(products, pk=pk)
    return request._product


def _product_modified(request, pk):
    """Latest change of the product or of its category."""
    product = _visible_product(request, pk)
    return max(product.updated_at, product.category.updated_at)


def _product_etag(request, pk):
    """The page also depends on the visitor; a pending message forbids a 304."""
    if len(get_messages(request)):
        return None
    parts = [
        str(pk),
        _product_modified(request, pk).isoformat(),
        str(request.user.pk),
        get_language(),
        request.COOKIES.get("csrftoken", ""),
    ]
    return '"' + hashlib.sha256("|".join(parts).encode()).hexdigest() + '"'


def _product_last_modified(request, pk):
    """Like the tag, withheld while a message is waiting to be shown."""
    return None if len(get_messages(request)) else _product_modified(request, pk)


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

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    template_name = "catalog/product_detail.html"
    context_object_name = "product"

    def get_object(self, queryset=None):
        """Reuse the object read by the conditional request checks."""
        return _visible_product(self.request, self.kwargs["pk"])


@login_not_required
@require_GET
def product_datasheet(request, pk):
    """Download the datasheet of a product the visitor may see."""
    product = _visible_product(request, pk)
    if not product.datasheet:
        raise Http404("No datasheet.")
    try:
        file = product.datasheet.open("rb")
    except FileNotFoundError as error:
        raise Http404("No datasheet.") from error
    return FileResponse(file, as_attachment=True, filename=f"datasheet-{product.pk}.pdf")


class ProductCreateView(StaffRequiredMixin, ModalFormMixin, CreateView):
    """Creation form.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    model = Product
    form_class = ProductForm
    success_url = reverse_lazy("products_index")
    modal_title = _("Create product")
    submit_label = _("Create")
    success_message = _("The product has been created.")


class ProductUpdateView(StaffRequiredMixin, ModalFormMixin, UpdateView):
    """Edit form.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    model = Product
    form_class = ProductForm
    success_url = reverse_lazy("products_index")
    modal_title = _("Edit product")
    submit_label = _("Save changes")
    success_message = _("The product has been updated.")


class ProductDeleteView(StaffRequiredMixin, ModalDeleteMixin, DeleteView):
    """Confirmation, then deletion by POST.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    model = Product
    success_url = reverse_lazy("products_index")
    modal_title = _("Delete product")
    success_message = _("The product has been deleted.")
    protected_message = _("This product has been ordered and cannot be deleted. Deactivate it instead.")
