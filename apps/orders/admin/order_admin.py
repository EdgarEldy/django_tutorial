"""Orders with their lines.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib import admin, messages
from django.utils.translation import gettext_lazy as _

from apps.core.history import record
from apps.core.models import HistoryEntry
from apps.orders import services
from apps.orders.admin.formset_changed_fields import formset_changed_fields
from apps.orders.admin.order_item_inline import OrderItemInline
from apps.orders.admin.read_only_when_closed import ReadOnlyWhenClosed
from apps.orders.models import Order


@admin.register(Order)
class OrderAdmin(ReadOnlyWhenClosed, admin.ModelAdmin):
    """Orders with their lines.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    list_display = ["__str__", "customer", "status", "total_amount", "created_at"]
    list_filter = ["status", "created_at"]
    list_select_related = ["customer"]
    search_fields = ["customer__last_name", "customer__email"]
    readonly_fields = ["status", "total_amount", "created_by"]
    inlines = [OrderItemInline]
    actions = ["confirm_selected"]

    def get_object(self, request, object_id, from_field=None):
        """Lock the order while it is saved or deleted.

        The change and delete views run in a transaction: a concurrent
        confirmation waits, and cannot be overwritten by an older status.
        """
        if request.method == "POST" and str(object_id).isdigit():
            Order.objects.select_for_update().filter(pk=object_id).first()
        return super().get_object(request, object_id, from_field)

    def get_actions(self, request):
        """The bulk deletion would ignore the pending rule."""
        actions = super().get_actions(request)
        actions.pop("delete_selected", None)
        return actions

    def has_confirm_permission(self, request):
        """The action needs its own permission."""
        return request.user.has_perm("orders.confirm_order")

    def save_model(self, request, obj, form, change):
        """Remember who created the order."""
        if not change:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)

    def save_formset(self, request, form, formset, change):
        """Copy the product price on new lines and compute the total."""
        for item in formset.save(commit=False):
            if item.pk is None or "product" in formset_changed_fields(formset, item):
                item.unit_price = item.product.unit_price
            item.save()
        for item in formset.deleted_objects:
            item.delete()
        order = form.instance
        order.total_amount = sum(item.subtotal for item in order.items.all())
        order.save(update_fields=["total_amount", "updated_at"])
        if change:
            record(order, HistoryEntry.Action.UPDATED, request.user)

    @admin.action(description=_("Confirm the selected orders"), permissions=["confirm"])
    def confirm_selected(self, request, queryset):
        """Each order is confirmed on its own."""
        confirmed, refused = services.confirm_many(queryset, request.user)
        self.message_user(request, _("%(count)s orders confirmed.") % {"count": confirmed})
        if refused:
            self.message_user(request, _("%(count)s orders refused.") % {"count": refused}, messages.WARNING)
