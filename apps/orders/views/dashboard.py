"""Home page: store figures for administrators, a welcome for the others.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.views.generic import TemplateView

from apps.orders import selectors


class DashboardView(TemplateView):
    """Home page: store figures for administrators, a welcome for the others.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    template_name = "core/dashboard.html"

    def get_context_data(self, **kwargs):
        """Figures are only computed for administrators."""
        context = super().get_context_data(**kwargs)
        if self.request.user.is_staff:
            context["figures"] = selectors.dashboard_figures()
        return context
