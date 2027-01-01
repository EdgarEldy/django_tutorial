"""Forms of the orders: the order, its lines and the list filters.

Total, price, status and author are never fields: the server decides them.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django import forms
from django.db.models import Q
from django.utils.translation import gettext_lazy as _

from apps.catalog.models import Product
from apps.customers.models import Customer
from apps.orders.models import Order, OrderItem
from apps.orders.services import MAX_QUANTITY


class ProductChoiceField(forms.ModelChoiceField):
    """Product list showing the current price.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def label_from_instance(self, product):
        """Name and price."""
        return f"{product.product_name} ({product.unit_price})"


class OrderForm(forms.ModelForm):
    """The order itself: only its customer is chosen.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    class Meta:
        model = Order
        fields = ["customer"]


class OrderItemForm(forms.ModelForm):
    """One line: a product and a quantity.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    product = ProductChoiceField(Product.objects.none(), label=_("product"))
    quantity = forms.IntegerField(min_value=1, max_value=MAX_QUANTITY, label=_("quantity"))

    class Meta:
        model = OrderItem
        fields = ["product", "quantity"]

    def __init__(self, *args, order=None, **kwargs):
        """Offer the active products, and those already on the order."""
        super().__init__(*args, **kwargs)
        available = Q(active=True)
        if order is not None and order.pk:
            available |= Q(order_items__order=order)
        self.fields["product"].queryset = Product.objects.filter(available).distinct().order_by("product_name")

    def _get_validation_exclusions(self):
        """Do not compare a line with the stored ones: saving replaces them all.

        Without this, swapping two products would be reported as a duplicate.
        Duplicates among the submitted lines are refused by the service.
        """
        return super()._get_validation_exclusions() | {"order"}


OrderItemFormSet = forms.inlineformset_factory(
    Order, OrderItem, form=OrderItemForm, extra=0, min_num=1, validate_min=True, max_num=50, validate_max=True
)


class OrderFilterForm(forms.Form):
    """Criteria of the order list.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    customer = forms.ModelChoiceField(
        Customer.objects.all(), required=False, empty_label=_("All customers"), label=_("customer")
    )
    status = forms.ChoiceField(
        required=False, label=_("status"), choices=[("", _("All statuses")), *Order.Status.choices]
    )
