"""Forms of the catalogue.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django import forms

from apps.catalog.models import Category, Product


class CategoryForm(forms.ModelForm):
    """Create and edit a category.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    class Meta:
        model = Category
        fields = ["category_name"]
        widgets = {"category_name": forms.TextInput(attrs={"placeholder": "e.g. Electronics"})}


class ProductForm(forms.ModelForm):
    """Create and edit a product.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    remove_datasheet = forms.BooleanField(required=False, label="Remove the datasheet")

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


class ProductFilterForm(forms.Form):
    """Criteria of the product list, read from the query string.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    category = forms.ModelChoiceField(Category.objects.all(), required=False, empty_label="All categories")
    name = forms.CharField(required=False, max_length=255)
    q = forms.CharField(required=False, max_length=255, label="Words")
    min_price = forms.DecimalField(required=False, min_value=0, max_digits=12, decimal_places=2)
    max_price = forms.DecimalField(required=False, min_value=0, max_digits=12, decimal_places=2)
    ordering = forms.ChoiceField(
        required=False,
        choices=[
            ("name", "Name, A to Z"),
            ("-name", "Name, Z to A"),
            ("price", "Price, low to high"),
            ("-price", "Price, high to low"),
        ],
    )

    def clean(self):
        """The price range must not be inverted."""
        data = super().clean()
        low, high = data.get("min_price"), data.get("max_price")
        if low is not None and high is not None and low > high:
            self.add_error("max_price", "The maximum is lower than the minimum.")
        return data
