"""View mixins shared by the applications: access, modals and deletion.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib import messages
from django.contrib.auth.mixins import UserPassesTestMixin
from django.db.models import ProtectedError
from django.http import HttpResponse, HttpResponseRedirect
from django.utils.translation import gettext_lazy as _


class StaffRequiredMixin(UserPassesTestMixin):
    """Reserve a view to administrators: others get a 403.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    raise_exception = True

    def test_func(self):
        """Staff accounts only."""
        return self.request.user.is_staff


class ModalMixin:
    """Serve a view either inside the modal or as a full page.

    A request carrying the `X-Modal` header receives an HTML fragment. After a
    success it receives 204 with `X-Redirect`, and the script loads that page.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    fragment_template_name = "partials/form_fragment.html"
    page_template_name = "partials/form_page.html"
    success_message = ""

    @property
    def is_modal(self):
        """Tell whether the request comes from the modal."""
        return self.request.headers.get("X-Modal") == "1"

    def get_template_names(self):
        """Fragment for the modal, page otherwise."""
        return [self.fragment_template_name if self.is_modal else self.page_template_name]

    def done(self, url):
        """Answer a successful POST in the way the caller expects."""
        if self.is_modal:
            return HttpResponse(status=204, headers={"X-Redirect": str(url)})
        return HttpResponseRedirect(url)


class ModalFormMixin(ModalMixin):
    """Create or update form shown in the modal.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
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


class ModalDeleteMixin(ModalMixin):
    """Confirmation of a deletion, shared by every resource.

    An object still referenced elsewhere is kept and the user is told why.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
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
