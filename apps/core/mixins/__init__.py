"""View mixins shared by the applications: access, modals and deletion.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from apps.core.mixins.staff_required_mixin import StaffRequiredMixin
from apps.core.mixins.modal_mixin import ModalMixin
from apps.core.mixins.modal_form_mixin import ModalFormMixin
from apps.core.mixins.modal_delete_mixin import ModalDeleteMixin

__all__ = [
    "StaffRequiredMixin",
    "ModalMixin",
    "ModalFormMixin",
    "ModalDeleteMixin",
]
