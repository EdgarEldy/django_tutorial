"""Stop a spreadsheet from reading a value as a formula.

Created edgar.muhamyangabo on 1/1/27
Author : edgar.muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""


def _safe_cell(value):
    """Stop a spreadsheet from reading a value as a formula."""
    return f"'{value}" if value[:1] in ("=", "+", "-", "@", "\t", "\r") else value
