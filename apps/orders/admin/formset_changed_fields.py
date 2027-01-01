"""Fields the user changed on the line that holds `item`.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""


def formset_changed_fields(formset, item):
    """Fields the user changed on the line that holds `item`."""
    return next((form.changed_data for form in formset.forms if form.instance is item), [])
