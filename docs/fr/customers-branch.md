# 5. Clients

Branche `feature/customers`. Avant : [Produits](products-branch.md). Après :
[Commandes](orders-branch.md).

**Objectif :** validation personnalisée, recherche, SQL, import de fichiers et traduction.

## Un champ à soi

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

Les `default_validators` s'appliquent partout où le champ est utilisé : formulaire, administration,
import. `to_python` normalise la valeur avant son enregistrement.

## Où placer la validation

| Endroit | Usage |
|---|---|
| Validateur de champ | Une valeur, réutilisable |
| `clean_<champ>` d'un formulaire | Ajuster ou vérifier un champ de ce formulaire |
| `clean` d'un formulaire | Règles portant sur plusieurs champs |
| Contrainte de base | Ce qui doit toujours être vrai |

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

## Chercher sur plusieurs mots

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

Chaque mot ajoute un `filter` : tous les mots doivent correspondre, chacun dans l'une des trois
colonnes.

## Du SQL, sans risque

`of_email_domain_raw` ci-dessus montre la règle : les valeurs voyagent comme **paramètres** (`%s` et
une liste), jamais dans le texte SQL. Construire la chaîne avec la valeur ouvrirait une injection
SQL. Le nom de la table, lui, vient du modèle et jamais de l'utilisateur. Comparez les deux :

```bash
python manage.py customer_report example.com
python manage.py customer_report example.com --orm
```

## Une commande de gestion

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

Réutiliser `CustomerForm` fait suivre aux lignes importées les mêmes règles qu'à l'écran.
`transaction.atomic` avec `set_rollback(True)` importe un fichier entièrement ou pas du tout.

## Traduction et fuseaux horaires

Les textes sont entourés de `gettext_lazy` (`_`) en Python et de `{% translate %}` dans les
templates. `LocaleMiddleware` choisit la langue. Les dates sont stockées en UTC et affichées dans le
fuseau du navigateur :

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
python manage.py makemessages -l fr     # collecte les textes (demande GNU gettext)
python manage.py compilemessages
```

## Vérifiez vos acquis

1. Pourquoi `gettext_lazy` et pas `gettext` dans un modèle ? *La classe est lue une fois au
   démarrage ; la langue n'est connue que pendant une requête.*
