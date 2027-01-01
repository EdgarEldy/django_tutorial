"""Fields the user changed on the line that holds `item`.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""


def formset_changed_fields(formset, item):
    """Fields the user changed on the line that holds `item`."""
    return next((form.changed_data for form in formset.forms if form.instance is item), [])
