# 7. Roles and permissions

Branch `feature/roles-permissions`. Previous: [Orders](orders-branch.md). Next:
[Signed tokens](token-management-branch.md).

**Goal:** replace "staff or not" with precise rights.

## Vocabulary

- **Authentication**: who are you? **Authorization**: what may you do?
- A **permission** is a right on a model, such as `catalog.add_product`. Django creates `add`,
  `change`, `delete` and `view` for each model; you declare others in `Meta.permissions`.
- A **group** gathers permissions. Here, a role is a group.

## The built-in roles

`apps/accounts/roles/constants.py`

```python
ADMIN = "ADMIN"
USER = "USER"
SYSTEM_ROLES = (ADMIN, USER)
```

| Role | Permissions | Given |
|---|---|---|
| `ADMIN` | Everything on categories, products, customers, orders, roles and users | By an administrator |
| `USER` | `view_category`, `view_product` | Automatically at registration |

Registration is public, so `USER` gives no access to any customer data.

## Creating them with a data migration

A **data migration** changes rows instead of the schema, so every database gets the roles.

`apps/accounts/migrations/0003_default_roles.py`

```python
def create_roles(apps, schema_editor):
    """Permissions are normally created after `migrate`: create them first."""
    database = schema_editor.connection.alias
    for label in APPS:
        config = global_apps.get_app_config(label)
        create_permissions(config, apps=apps, using=database, verbosity=0)

    Group = apps.get_model("auth", "Group")
    Permission = apps.get_model("auth", "Permission")
    User = apps.get_model("accounts", "User")
    admin, _ = Group.objects.using(database).get_or_create(name="ADMIN")
    user, _ = Group.objects.using(database).get_or_create(name="USER")
    for app_label, model in MANAGED:
        admin.permissions.add(
            *Permission.objects.using(database).filter(
                content_type__app_label=app_label, content_type__model=model
            )
        )
    user.permissions.add(
        *Permission.objects.using(database).filter(
            content_type__app_label="catalog", codename__in=USER_CODENAMES
        )
    )
    # Staff accounts managed the store before roles existed: they keep doing so.
    for account in User.objects.using(database).all():
        account.groups.add(admin if account.is_staff else user)
```

`apps.get_model` returns the model as it was at that point of history. Importing the current class
would break old migrations when the model changes.

## Protecting views

Class views use `PermissionRequiredMixin` with `permission_required`; function views use a
decorator:

`apps/orders/views/confirm.py`

```python
@require_POST
@permission_required("orders.confirm_order", raise_exception=True)
def confirm(request, pk):
    """Confirm an order."""
    return _change_status(request, pk, services.confirm_order, _("The order has been confirmed."))
```

## Object-level rules

Django permissions are per model. "Only your own orders" is a filter:

`apps/orders/selectors/visible_orders.py`

```python
def visible_orders(user):
    """Object-level rule: every order with `view_order`, else only one's own."""
    if user.has_perm("orders.view_order"):
        return Order.objects.all()
    return Order.objects.filter(created_by=user)
```

Every order view starts from this queryset, so someone else's order answers 404, not 403: its
existence is not revealed.

## In templates

Hiding a button is comfort; the view check is the protection. Templates use `perms`:

`templates/base.html`

```django
      {% if perms.auth.view_group or perms.accounts.view_user %}
        <div class="nav-section-title">{% translate "Admin" %}</div>
        {% if perms.accounts.view_user %}{% url "users_index" as url %}{% include "partials/nav_item.html" with label=_("Users") %}{% endif %}
        {% if perms.auth.view_group %}
          {% url "roles_index" as url %}{% include "partials/nav_item.html" with label=_("Roles") %}
          {% url "permissions_index" as url %}{% include "partials/nav_item.html" with label=_("Permissions") %}
        {% endif %}
      {% endif %}
    </div>
```

## No privilege escalation

`apps/accounts/forms/role_form.py`

```python
class RoleForm(forms.ModelForm):
    """Name and permissions of a role.

    Nobody can grant or withdraw a permission they do not hold themselves.
    """

    permissions = PermissionChoiceField(
        Permission.objects.none(), required=False, widget=forms.CheckboxSelectMultiple, label=_("Permissions")
    )

    class Meta:
        model = Group
        fields = ["name", "permissions"]

    def __init__(self, *args, editor, **kwargs):
        """Limit the choices to what the editor holds; lock built-in names."""
        super().__init__(*args, **kwargs)
        grantable = roles.managed_permissions()
        if not editor.is_superuser:
            held = editor.get_all_permissions()
            ids = [p.pk for p in grantable if f"{p.content_type.app_label}.{p.codename}" in held]
            grantable = grantable.filter(pk__in=ids)
        self.fields["permissions"].queryset = grantable
        self.kept = []
        if self.instance.pk:
            self.kept = list(self.instance.permissions.exclude(pk__in=grantable.values("pk")))
        if self.instance.name in roles.SYSTEM_ROLES:
            self.fields["name"].disabled = True

    def _save_m2m(self):
        """Put back the permissions the editor could not see."""
        super()._save_m2m()
        if self.kept:
            self.instance.permissions.add(*self.kept)
```

An editor only offers permissions they hold.

## A system check

`apps/accounts/checks.py`

```python
@checks.register(checks.Tags.database)
def check_system_roles(app_configs=None, databases=None, **kwargs):
    """Warn when a built-in role is missing, with `check --database default`."""
    if not databases:
        return []
    from django.contrib.auth.models import Group

    try:
        found = set(Group.objects.filter(name__in=SYSTEM_ROLES).values_list("name", flat=True))
    except DatabaseError:
        return []
    return [
        checks.Warning(
            f"The {name} role is missing.",
            hint="Create it on /roles/, or replay the accounts.0003_default_roles migration.",
            id="accounts.W001",
        )
        for name in SYSTEM_ROLES
        if name not in found
    ]
```

```bash
python manage.py check --database default
```

## Check your understanding

1. A user has no `view_order`. What does `/orders/` show? *The orders they created.*
2. Is hiding the "Delete" link enough? *No: anyone can type the URL.*
