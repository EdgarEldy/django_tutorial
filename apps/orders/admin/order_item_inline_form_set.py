"""The limits of the services, applied to the admin lines.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django import forms
from django.utils.translation import gettext_lazy as _

from apps.orders import services


class OrderItemInlineFormSet(forms.BaseInlineFormSet):
    """The limits of the services, applied to the admin lines.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def clean(self):
        """Check quantities, inactive products and the total."""
        super().clean()
        total = 0
        for form in self.forms:
            data = getattr(form, "cleaned_data", {})
            product, quantity = data.get("product"), data.get("quantity")
            if data.get("DELETE") or product is None or quantity is None:
                continue
            if quantity > services.MAX_QUANTITY:
                raise forms.ValidationError(_("A quantity must be between 1 and 10000."))
            if not product.active:
                raise forms.ValidationError(
                    _("An inactive product cannot be ordered: %(names)s."), params={"names": product.product_name}
                )
            kept = form.instance.pk and "product" not in form.changed_data
            total += quantity * (form.instance.unit_price if kept else product.unit_price)
        if total > services.MAX_TOTAL:
            raise forms.ValidationError(_("The total of the order is too large."))
