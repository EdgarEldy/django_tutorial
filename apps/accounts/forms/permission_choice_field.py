"""Checkboxes naming the model and the permission.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django import forms


class PermissionChoiceField(forms.ModelMultipleChoiceField):
    """Checkboxes naming the model and the permission.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def label_from_instance(self, permission):
        """Readable label."""
        model = permission.content_type.model_class()
        subject = model._meta.verbose_name if model else permission.content_type.model
        return f"{str(subject).capitalize()}: {permission.name}"
