"""Create or update form shown in the modal.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib import messages
from django.utils.translation import gettext_lazy as _

from apps.core.mixins.modal_mixin import ModalMixin


class ModalFormMixin(ModalMixin):
    """Create or update form shown in the modal.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    modal_title = ""
    submit_label = _("Save")

    def get_context_data(self, **kwargs):
        """Give the fragment its title, button and cancel link."""
        return super().get_context_data(
            modal_title=self.modal_title,
            submit_label=self.submit_label,
            cancel_url=self.get_cancel_url(),
            **kwargs,
        )

    def get_cancel_url(self):
        """The list the form was opened from."""
        return str(self.success_url)

    def form_valid(self, form):
        """Save, leave a message and close the modal."""
        self.object = form.save()
        messages.success(self.request, self.success_message)
        return self.done(self.get_success_url())
