"""Own account: identity, state, roles and permissions.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.views.generic import TemplateView


class ProfileDetailView(TemplateView):
    """Own account: identity, state, roles and permissions.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    template_name = "accounts/profile.html"

    def get_context_data(self, **kwargs):
        """The permissions held directly and through the roles."""
        return super().get_context_data(permissions=sorted(self.request.user.get_all_permissions()), **kwargs)
