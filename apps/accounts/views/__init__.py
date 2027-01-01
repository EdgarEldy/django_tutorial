"""Pages of the authentication, the roles and the permissions.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from apps.accounts.views.register import RegisterView
from apps.accounts.views.register_done import RegisterDoneView
from apps.accounts.views.activate import ActivateView
from apps.accounts.views.login import LoginView
from apps.accounts.views.password_reset import PasswordResetView
from apps.accounts.views.password_reset_confirm import PasswordResetConfirmView
from apps.accounts.views.role_list import RoleListView
from apps.accounts.views.role_detail import RoleDetailView
from apps.accounts.views.role_form_mixin import RoleFormMixin
from apps.accounts.views.role_create import RoleCreateView
from apps.accounts.views.role_update import RoleUpdateView
from apps.accounts.views.role_delete import RoleDeleteView
from apps.accounts.views.permission_list import PermissionListView
from apps.accounts.views.user_list import UserListView
from apps.accounts.views.user_update import UserUpdateView
from apps.accounts.views.user_delete import UserDeleteView
from apps.accounts.views.profile import ProfileView
from apps.accounts.views.password_change import PasswordChangeView
from apps.accounts.views.profile_detail import ProfileDetailView
from apps.accounts.views.user_lock import UserLockView
from apps.accounts.views.user_unlock import UserUnlockView

__all__ = [
    "RegisterView",
    "RegisterDoneView",
    "ActivateView",
    "LoginView",
    "PasswordResetView",
    "PasswordResetConfirmView",
    "RoleListView",
    "RoleDetailView",
    "RoleFormMixin",
    "RoleCreateView",
    "RoleUpdateView",
    "RoleDeleteView",
    "PermissionListView",
    "UserListView",
    "UserUpdateView",
    "UserDeleteView",
    "ProfileView",
    "PasswordChangeView",
    "ProfileDetailView",
    "UserLockView",
    "UserUnlockView",
]
