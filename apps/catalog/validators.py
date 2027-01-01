"""Checks on the uploaded product datasheet.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.utils.translation import gettext_lazy as _

MAX_DATASHEET_SIZE = 2 * 1024 * 1024

validate_pdf_extension = FileExtensionValidator(["pdf"])


def validate_datasheet(file):
    """Refuse a file that is too large or does not start like a PDF."""
    if getattr(file, "_committed", False):
        # Already stored and checked; it may even be missing from the disk.
        return
    if file.size > MAX_DATASHEET_SIZE:
        raise ValidationError(_("The file must not exceed 2 MB."), code="file_too_large")
    position = file.tell()
    file.seek(0)
    header = file.read(5)
    file.seek(position)
    if header != b"%PDF-":
        raise ValidationError(_("The file is not a PDF document."), code="not_a_pdf")
