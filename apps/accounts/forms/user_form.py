"""Identity, roles and lock of an account, as an administrator sets them.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.utils.translation import gettext_lazy as _


class UserForm(forms.ModelForm):
    """Identity, roles and lock of an account, as an administrator sets them.

    Nobody gives or withdraws a role holding permissions they lack, nor renames
    an account holding one, as its email receives the password reset links.
    Nobody changes their own account here: the profile page does.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    roles = forms.ModelMultipleChoiceField(
        Group.objects.none(), required=False, widget=forms.CheckboxSelectMultiple, label=_("Roles")
    )

    class Meta:
        model = get_user_model()
        fields = ["username", "email", "account_locked"]
        labels = {"account_locked": _("Locked")}
        help_texts = {"username": _("Required. 150 characters or fewer. Letters, digits and ./+/-/_ only.")}

    def __init__(self, *args, editor, **kwargs):
        """Offer the roles the editor may give."""
        super().__init__(*args, **kwargs)
        grantable = Group.objects.order_by("name")
        if not editor.is_superuser:
            held = editor.get_all_permissions()
            ids = [
                group.pk
                for group in grantable.prefetch_related("permissions__content_type")
                if all(f"{p.content_type.app_label}.{p.codename}" in held for p in group.permissions.all())
            ]
            grantable = grantable.filter(pk__in=ids)
        self.fields["roles"].queryset = grantable
        current = self.instance.groups.all()
        self.fields["roles"].initial = list(current.filter(pk__in=grantable.values("pk")))
        self.kept = list(current.exclude(pk__in=grantable.values("pk")))
        if self.instance.pk == editor.pk:
            for field in self.fields.values():
                field.disabled = True
        elif self.kept:
            self.fields["username"].disabled = True
            self.fields["email"].disabled = True

    def clean_email(self):
        """Emails are stored in lower case."""
        return self.cleaned_data["email"].lower()

    def _save_m2m(self):
        """Replace the offered roles and keep the others."""
        super()._save_m2m()
        self.instance.groups.set([*self.cleaned_data["roles"], *self.kept])
