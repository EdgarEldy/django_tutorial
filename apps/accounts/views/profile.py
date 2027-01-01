"""Change one's own name and email.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib.auth import get_user_model
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _
from django.views.generic import UpdateView

from apps.accounts.forms import ProfileForm
from apps.core.mixins import ModalFormMixin


class ProfileView(ModalFormMixin, UpdateView):
    """Change one's own name and email.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    form_class = ProfileForm
    context_object_name = "account"
    success_url = reverse_lazy("profile")
    modal_title = _("Edit profile")
    submit_label = _("Save changes")
    success_message = _("Your profile has been updated.")

    def get_object(self, queryset=None):
        """A fresh copy: a refused form must not alter `request.user`."""
        return get_user_model()._default_manager.get(pk=self.request.user.pk)

