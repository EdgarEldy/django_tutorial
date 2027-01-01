"""A category, its figures and its products ranked by price.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.auth.decorators import login_not_required
from django.db.models import Prefetch
from django.utils.decorators import method_decorator
from django.views.generic import DetailView

from apps.catalog.models import Category, Product


@method_decorator(login_not_required, name="dispatch")
class CategoryDetailView(DetailView):
    """A category, its figures and its products ranked by price.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    context_object_name = "category"

    def get_queryset(self):
        """Fetch the products in one extra query."""
        products = Product.objects.visible_to(self.request.user).with_price_rank().order_by("price_rank", "pk")
        return (
            Category.objects.with_product_count(only_active=not self.request.user.has_perm("catalog.change_product"))
            .with_top_product()
            .prefetch_related(Prefetch("products", queryset=products, to_attr="ranked_products"))
        )
