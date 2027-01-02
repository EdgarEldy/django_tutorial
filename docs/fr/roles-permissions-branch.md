# 7. Rôles et permissions

Branche `feature/roles-permissions`. Avant : [Commandes](orders-branch.md). Après :
[Jetons signés](token-management-branch.md).

**Objectif :** remplacer « de l'équipe ou non » par des droits précis.

## Vocabulaire

- **Authentification** : qui êtes-vous ? **Autorisation** : que pouvez-vous faire ?
- Une **permission** est un droit sur un modèle, comme `catalog.add_product`. Django crée `add`,
  `change`, `delete` et `view` pour chaque modèle ; les autres se déclarent dans `Meta.permissions`.
- Un **groupe** rassemble des permissions. Ici, un rôle est un groupe.

## Les rôles prédéfinis

`apps/accounts/roles/constants.py`

```python
ADMIN = "ADMIN"
USER = "USER"
SYSTEM_ROLES = (ADMIN, USER)
```

| Rôle | Permissions | Attribution |
|---|---|---|
| `ADMIN` | Tout sur les catégories, produits, clients, commandes, rôles et utilisateurs | Par un administrateur |
| `USER` | `view_category`, `view_product` | Automatique à l'inscription |

L'inscription est publique : `USER` ne donne donc accès à aucune donnée de client.

## Les créer avec une migration de données

Une **migration de données** modifie des lignes et non le schéma : chaque base reçoit les rôles.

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

`apps.get_model` renvoie le modèle tel qu'il était à ce point de l'historique. Importer la classe
actuelle casserait les anciennes migrations quand le modèle change.

## Protéger les vues

Les vues classes utilisent `PermissionRequiredMixin` avec `permission_required` ; les vues fonctions
un décorateur :

`apps/orders/views/confirm.py`

```python
@require_POST
@permission_required("orders.confirm_order", raise_exception=True)
def confirm(request, pk):
    """Confirm an order."""
    return _change_status(request, pk, services.confirm_order, _("The order has been confirmed."))
```

## Des règles par objet

Les permissions de Django portent sur un modèle. « Seulement vos commandes » est un filtre :

`apps/orders/selectors/visible_orders.py`

```python
def visible_orders(user):
    """Object-level rule: every order with `view_order`, else only one's own."""
    if user.has_perm("orders.view_order"):
        return Order.objects.all()
    return Order.objects.filter(created_by=user)
```

Toutes les vues de commandes partent de ce queryset : la commande d'autrui répond 404, et non 403,
son existence n'est pas révélée.

## Dans les templates

Masquer un bouton est un confort ; la protection est le contrôle dans la vue. Les templates
utilisent `perms` :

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

## Pas d'élévation de privilèges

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

Un éditeur ne propose que les permissions qu'il possède.

## Un contrôle système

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

## Vérifiez vos acquis

1. Un utilisateur n'a pas `view_order`. Que montre `/orders/` ? *Les commandes qu'il a saisies.*
2. Suffit-il de masquer le lien « Supprimer » ? *Non : n'importe qui peut taper l'URL.*
