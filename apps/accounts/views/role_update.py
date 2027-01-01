"""Change of a role.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.utils.translation import gettext_lazy as _
from django.views.generic import UpdateView

from apps.accounts.views.role_form_mixin import RoleFormMixin


class RoleUpdateView(RoleFormMixin, UpdateView):
    """Change of a role.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    permission_required = "auth.change_group"
    modal_title = _("Edit role")
    submit_label = _("Save changes")
    success_message = _("The role has been updated.")
