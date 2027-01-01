"""Values every template needs about the signed-in account.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""


def account_menu(request):
    """Name and initial shown by the user menu."""
    user = getattr(request, "user", None)
    if user is None or not user.is_authenticated:
        return {}
    name = user.get_full_name() or user.get_username()
    return {"account_name": name, "account_initial": name[:1].upper()}
