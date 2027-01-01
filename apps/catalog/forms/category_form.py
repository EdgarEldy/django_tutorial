"""Create and edit a category.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django import forms

from apps.catalog.models import Category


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
