"""New role.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.utils.translation import gettext_lazy as _
from django.views.generic import CreateView

from apps.accounts.views.role_form_mixin import RoleFormMixin


class RoleCreateView(RoleFormMixin, CreateView):
    """New role.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    permission_required = "auth.add_group"
    modal_title = _("Create role")
    submit_label = _("Create")
    success_message = _("The role has been created.")
