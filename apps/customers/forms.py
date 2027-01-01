"""Form of the customers.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django import forms

from apps.customers.models import Customer


class CustomerForm(forms.ModelForm):
    """Create and edit a customer; also validates imported rows.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    class Meta:
        model = Customer
        fields = ["first_name", "last_name", "telephone", "email", "address"]
        widgets = {"telephone": forms.TextInput(attrs={"placeholder": "+257 79 123 456"})}

    def clean_email(self):
        """Emails are stored in lower case."""
        return self.cleaned_data["email"].lower()
