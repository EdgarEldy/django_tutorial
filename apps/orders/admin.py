"""Back office of the orders.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib import admin, messages
from django.utils.translation import gettext_lazy as _

from apps.orders import services
from apps.orders.models import Order, OrderItem, PendingOrder


class OrderItemInline(admin.TabularInline):
    """Lines edited inside the order; the price is set by the server.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    model = OrderItem
    extra = 0
    min_num = 1
    fields = ["product", "quantity", "unit_price"]
    readonly_fields = ["unit_price"]

    def get_formset(self, request, obj=None, **kwargs):
        """An order cannot be saved without a line."""
        return super().get_formset(request, obj, validate_min=True, **kwargs)

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        """Only active products can be added."""
        field = super().formfield_for_foreignkey(db_field, request, **kwargs)
        if db_field.name == "product":
            field.queryset = field.queryset.filter(active=True)
        return field


class ReadOnlyWhenClosed:
    """Apply the pending rule of the services to the admin.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    def has_change_permission(self, request, obj=None):
        """A confirmed or cancelled order cannot be edited."""
        return super().has_change_permission(request, obj) and (obj is None or obj.is_pending)

    def has_delete_permission(self, request, obj=None):
        """Nor deleted."""
        return super().has_delete_permission(request, obj) and (obj is None or obj.is_pending)


@admin.register(Order)
class OrderAdmin(ReadOnlyWhenClosed, admin.ModelAdmin):
    """Orders with their lines.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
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

    def get_actions(self, request):
        """The bulk deletion would ignore the pending rule."""
        actions = super().get_actions(request)
        actions.pop("delete_selected", None)
        return actions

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

    @admin.action(description=_("Confirm the selected orders"), permissions=["change"])
    def confirm_selected(self, request, queryset):
        """Each order is confirmed on its own."""
        confirmed, refused = services.confirm_many(queryset, request.user)
        self.message_user(request, _("%(count)s orders confirmed.") % {"count": confirmed})
        if refused:
            self.message_user(request, _("%(count)s orders refused.") % {"count": refused}, messages.WARNING)


def formset_changed_fields(formset, item):
    """Fields the user changed on the line that holds `item`."""
    return next((form.changed_data for form in formset.forms if form.instance is item), [])


@admin.register(PendingOrder)
class PendingOrderAdmin(OrderAdmin):
    """The same screen, restricted by the proxy manager.

    Created edgar.muhamyangabo on 1/1/27
    Author : edgar.muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    list_filter = ["created_at"]
