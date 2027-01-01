"""Admin pages of the user accounts.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.translation import gettext_lazy as _

from apps.accounts import services
from apps.accounts.models import User
from apps.accounts.selectors import manageable_accounts


@admin.register(User)
class AccountAdmin(UserAdmin):
    """Django's user admin, extended with the account lock.

    The lock actions leave a `LogEntry`, shown in the history of each account.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    list_display = ["username", "email", "is_active", "account_locked", "is_staff"]
    list_filter = ["account_locked", "is_active", "is_staff", "groups"]
    search_fields = ["username", "email"]
    actions = ["lock_accounts", "unlock_accounts"]
    fieldsets = UserAdmin.fieldsets + (("Security", {"fields": ["account_locked"]}),)
    add_fieldsets = (
        (None, {"classes": ["wide"], "fields": ["username", "email", "password1", "password2"]}),
    )

    @admin.action(description=_("Lock selected accounts"), permissions=["change"])
    def lock_accounts(self, request, queryset):
        """Lock all but one's own account."""
        self._set_lock(request, queryset.exclude(pk=request.user.pk), True)

    @admin.action(description=_("Unlock selected accounts"), permissions=["change"])
    def unlock_accounts(self, request, queryset):
        """Unlock the selection."""
        self._set_lock(request, queryset, False)

    def _set_lock(self, request, queryset, locked):
        """Apply to the manageable accounts whose state changes, and log each one."""
        allowed = manageable_accounts(request.user).values("pk")
        changed = list(queryset.filter(pk__in=allowed, account_locked=not locked))
        for account in changed:
            services.set_account_lock(account, locked)
            self.log_change(request, account, "Locked." if locked else "Unlocked.")
        self.message_user(request, _("%(count)d accounts updated.") % {"count": len(changed)})
