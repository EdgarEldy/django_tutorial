"""Name and permissions of a role.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django import forms
from django.contrib.auth.models import Group, Permission
from django.utils.translation import gettext_lazy as _

from apps.accounts import roles
from apps.accounts.forms.permission_choice_field import PermissionChoiceField


class RoleForm(forms.ModelForm):
    """Name and permissions of a role.

    Nobody can grant or withdraw a permission they do not hold themselves.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    permissions = PermissionChoiceField(
        Permission.objects.none(), required=False, widget=forms.CheckboxSelectMultiple, label=_("Permissions")
    )

    class Meta:
        model = Group
        fields = ["name", "permissions"]

    def __init__(self, *args, editor, **kwargs):
        """Limit the choices to what the editor holds; lock built-in names."""
        super().__init__(*args, **kwargs)
        grantable = roles.managed_permissions()
        if not editor.is_superuser:
            held = editor.get_all_permissions()
            ids = [p.pk for p in grantable if f"{p.content_type.app_label}.{p.codename}" in held]
            grantable = grantable.filter(pk__in=ids)
        self.fields["permissions"].queryset = grantable
        self.kept = []
        if self.instance.pk:
            self.kept = list(self.instance.permissions.exclude(pk__in=grantable.values("pk")))
        if self.instance.name in roles.SYSTEM_ROLES:
            self.fields["name"].disabled = True

    def _save_m2m(self):
        """Put back the permissions the editor could not see."""
        super()._save_m2m()
        if self.kept:
            self.instance.permissions.add(*self.kept)
