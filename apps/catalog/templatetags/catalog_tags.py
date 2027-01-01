"""`highlight` filter and `result_summary` tag.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
import re

from django import template
from django.utils.html import escape
from django.utils.safestring import mark_safe
from django.utils.translation import gettext as _

register = template.Library()


@register.filter
def highlight(value, term):
    """Mark the searched term inside a value, escaping everything else."""
    text = str(value)
    if not term:
        return text
    parts = re.split(f"({re.escape(term)})", text, flags=re.IGNORECASE)
    # With one capturing group, the odd parts are the matches.
    return mark_safe(
        "".join(f"<mark>{escape(part)}</mark>" if i % 2 else escape(part) for i, part in enumerate(parts))
    )


@register.simple_tag
def result_summary(page):
    """Say which part of the results a page shows."""
    total = page.paginator.count
    if not total:
        return _("No result")
    values = {"start": page.start_index(), "end": page.end_index(), "total": total}
    return _("%(start)s-%(end)s of %(total)s") % values
