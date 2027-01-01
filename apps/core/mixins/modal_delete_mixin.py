"""Confirmation of a deletion, shared by every resource.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib import messages
from django.db.models import ProtectedError
from django.utils.translation import gettext_lazy as _

from apps.core.mixins.modal_mixin import ModalMixin


class ModalDeleteMixin(ModalMixin):
    """Confirmation of a deletion, shared by every resource.

    An object still referenced elsewhere is kept and the user is told why.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    fragment_template_name = "partials/confirm_fragment.html"
    page_template_name = "partials/confirm_page.html"
    modal_title = _("Delete")
    protected_message = _("This item is still used and cannot be deleted.")

    def get_context_data(self, **kwargs):
        """Give the confirmation its title and cancel link."""
        return super().get_context_data(
            modal_title=self.modal_title, cancel_url=str(self.success_url), **kwargs
        )

    def form_valid(self, form):
        """Delete on POST, unless the database protects the object."""
        try:
            self.object.delete()
        except ProtectedError:
            messages.error(self.request, self.protected_message)
        else:
            messages.success(self.request, self.success_message)
        return self.done(self.get_success_url())
