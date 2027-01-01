"""Create and edit a product.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django import forms
from django.utils.translation import gettext_lazy as _

from apps.catalog.models import Product


class ProductForm(forms.ModelForm):
    """Create and edit a product.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    remove_datasheet = forms.BooleanField(required=False, label=_("Remove the datasheet"))

    class Meta:
        model = Product
        fields = ["category", "product_name", "unit_price", "description", "active", "datasheet"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 3}),
            "unit_price": forms.NumberInput(attrs={"step": "0.01", "min": "0.01"}),
            # A plain file input: the stored file has no public media URL.
            "datasheet": forms.FileInput(attrs={"accept": "application/pdf"}),
        }

    def __init__(self, *args, **kwargs):
        """Offer the removal only when there is a file."""
        super().__init__(*args, **kwargs)
        if not self.instance.datasheet:
            del self.fields["remove_datasheet"]

    def save(self, commit=True):
        """Drop the file when asked, unless a new one replaces it."""
        if self.cleaned_data.get("remove_datasheet") and not self.files.get("datasheet"):
            self.instance.datasheet = ""
        return super().save(commit)
