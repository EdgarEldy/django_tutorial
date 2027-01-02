# 5. Customers

Branch `feature/customers`. Previous: [Products](products-branch.md). Next: [Orders](orders-branch.md).

**Goal:** custom validation, search, raw SQL, file imports and translation.

## A field of your own

`apps/customers/validators.py`

```python
def validate_telephone(value):
    """Refuse a value that cannot be a telephone number."""
    digits = sum(character.isdigit() for character in value)
    if not TELEPHONE.match(value) or not MINIMUM_DIGITS <= digits <= MAXIMUM_DIGITS:
        raise ValidationError(
            _("Enter a telephone number of 6 to 15 digits, for example +257 79 123 456."),
            code="invalid_telephone",
        )
```

`apps/customers/fields.py`

```python
class TelephoneField(models.CharField):
    """A CharField that validates telephone numbers and collapses their spaces."""

    default_validators = [validate_telephone]

    def __init__(self, *args, **kwargs):
        """Fifty characters unless told otherwise."""
        kwargs.setdefault("max_length", 50)
        super().__init__(*args, **kwargs)

    def to_python(self, value):
        """Store a single space between groups."""
        value = super().to_python(value)
        return " ".join(value.split()) if value else value
```

`default_validators` apply wherever the field is used: form, admin, import. `to_python` normalises
the value before it is stored.

## Where validation lives

| Place | Use |
|---|---|
| Field validator | One value, reusable |
| `clean_<field>` in a form | Adjust or check one field of that form |
| `clean` in a form | Rules involving several fields |
| Database constraint | What must always be true |

`apps/customers/forms.py`

```python
class CustomerForm(forms.ModelForm):
    """Create and edit a customer; also validates imported rows."""

    class Meta:
        model = Customer
        fields = ["first_name", "last_name", "telephone", "email", "address"]
        widgets = {"telephone": forms.TextInput(attrs={"placeholder": "+257 79 123 456"})}

    def clean_email(self):
        """Emails are stored in lower case."""
        return self.cleaned_data["email"].lower()
```

## Search on several words

`apps/customers/managers.py`

```python
class CustomerQuerySet(models.QuerySet):
    """Search and reports."""

    def search(self, term):
        """Customers matching every word in a first name, last name or email."""
        queryset = self
        for word in term.replace("\x00", "").split():
            queryset = queryset.filter(
                models.Q(first_name__icontains=word)
                | models.Q(last_name__icontains=word)
                | models.Q(email__icontains=word)
            )
        return queryset

    def of_email_domain(self, domain):
        """Customers of one email domain, written with the ORM."""
        return self.filter(email__iendswith=f"@{domain}").order_by("email")

    def of_email_domain_raw(self, domain):
        """The same report in SQL. The value travels as a parameter, never in the text."""
        table = self.model._meta.db_table
        return self.raw(
            f"SELECT * FROM {table} WHERE split_part(lower(email), '@', 2) = lower(%s) ORDER BY email",
            [domain],
        )
```

Each word adds a `filter`, so all words must match, each in any of three columns.

## Raw SQL, safely

`of_email_domain_raw` above shows the rule: values travel as **parameters** (`%s` and a list), never
inside the SQL string. Building the string with the value would allow SQL injection. The table name comes from the model, never from the user. Compare both:

```bash
python manage.py customer_report example.com
python manage.py customer_report example.com --orm
```

## A management command

`apps/customers/management/commands/import_customers.py`

```python
class Command(BaseCommand):
    """Import each file entirely or not at all."""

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
```

Reusing `CustomerForm` means imported rows follow the same rules as the screen. `transaction.atomic`
with `set_rollback(True)` imports a file entirely or not at all.

## Translation and time zones

Texts are wrapped in `gettext_lazy` (`_`) in Python and `{% translate %}` in templates.
`LocaleMiddleware` picks the language. Dates are stored in UTC and shown in the browser's zone:

`apps/core/middleware/timezone_middleware.py`

```python
class TimezoneMiddleware:
    """Show dates in the time zone of the browser, sent in the `timezone` cookie.

    Dates stay stored in UTC. An unknown name is ignored.
    """

    def __init__(self, get_response):
        """Keep the next step of the chain."""
        self.get_response = get_response

    def __call__(self, request):
        """Activate the zone for the duration of the request."""
        name = unquote(request.COOKIES.get("timezone", ""))
        try:
            timezone.activate(zoneinfo.ZoneInfo(name)) if name else timezone.deactivate()
        except (zoneinfo.ZoneInfoNotFoundError, ValueError, OSError):
            timezone.deactivate()
        return self.get_response(request)
```

```bash
python manage.py makemessages -l fr     # collect the texts (needs GNU gettext)
python manage.py compilemessages
```

## Check your understanding

1. Why `gettext_lazy` and not `gettext` in a model? *The class is read once at start; the language
   is only known during a request.*
