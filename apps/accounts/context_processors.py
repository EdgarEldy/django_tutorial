"""Values every template needs about the signed-in account.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""


def account_menu(request):
    """Name, initials and role shown by the user menu."""
    user = getattr(request, "user", None)
    if user is None or not user.is_authenticated:
        return {}
    name = user.get_full_name() or user.get_username()
    initials = user.first_name[:1] + user.last_name[:1] or name[:1]
    return {
        "account_name": name,
        "account_initial": initials.upper(),
        # A callable: the query only runs when a template shows the role.
        "account_role": lambda: user.groups.order_by("name").values_list("name", flat=True).first(),
    }
