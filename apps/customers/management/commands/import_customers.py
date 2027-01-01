"""`import_customers`: load customers from CSV files.

Created by Edgar Muhamyangabo on 1/1/27
Author : Edgar Muhamyangabo
Date : 1/1/27
Project : django_tutorial
"""
import csv

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.customers.forms import CustomerForm


class Command(BaseCommand):
    """Import each file entirely or not at all.

    Created by Edgar Muhamyangabo on 1/1/27
    Author : Edgar Muhamyangabo
    Date : 1/1/27
    Project : django_tutorial
    """

    help = "Import customers from CSV files with the columns first_name, last_name, telephone, email, address."

    def add_arguments(self, parser):
        """One or several files."""
        parser.add_argument("files", nargs="+")

    def handle(self, *args, **options):
        """Process the files in turn and fail if one of them was refused."""
        refused = [name for name in options["files"] if not self.import_file(name)]
        if refused:
            raise CommandError(f"Not imported: {', '.join(refused)}")

    def import_file(self, name):
        """One transaction per file: a single bad row cancels it."""
        errors = []
        try:
            with open(name, encoding="utf-8-sig", newline="") as handle, transaction.atomic():
                count = 0
                for line, row in enumerate(csv.DictReader(handle), 2):
                    form = CustomerForm(row)
                    if form.is_valid():
                        form.save()
                        count += 1
                    else:
                        errors.extend(
                            f"{name}:{line}: {field}: {' '.join(messages)}" for field, messages in form.errors.items()
                        )
                if errors:
                    transaction.set_rollback(True)
        except (OSError, UnicodeDecodeError, csv.Error) as error:
            errors.append(f"{name}: {error}")
        if errors:
            self.stderr.write("\n".join(errors))
            return False
        self.stdout.write(self.style.SUCCESS(f"{name}: {count} customers imported."))
        return True
