"""Create and edit a category.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django import forms

from apps.catalog.models import Category


class CategoryForm(forms.ModelForm):
    """Create and edit a category.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    class Meta:
        model = Category
        fields = ["category_name"]
        widgets = {"category_name": forms.TextInput(attrs={"placeholder": "e.g. Electronics"})}
