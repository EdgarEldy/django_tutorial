"""Apply the pending rule of the services to the admin.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""


class ReadOnlyWhenClosed:
    """Apply the pending rule of the services to the admin.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def has_change_permission(self, request, obj=None):
        """A confirmed or cancelled order cannot be edited."""
        return super().has_change_permission(request, obj) and (obj is None or obj.is_pending)

    def has_delete_permission(self, request, obj=None):
        """Nor deleted."""
        return super().has_delete_permission(request, obj) and (obj is None or obj.is_pending)
